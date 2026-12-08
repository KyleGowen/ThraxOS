[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Validate', 'Status', 'Install')]
    [string]$Action,

    [Parameter(Mandatory)]
    [ValidateSet(1, 2)]
    [int]$Pad,

    [ValidateSet('Idle', 'Pressed')]
    [string]$Slot = 'Idle',

    [string]$Gif,

    [ValidatePattern('^[0-9A-Fa-f]{64}$')]
    [string]$ExpectedSha256,

    [ValidatePattern('^#[0-9A-Fa-f]{6}$')]
    [string]$Underglow,

    [ValidateSet('PanelColors', 'GifAnimations')]
    [string]$PlaybackMode,

    [string]$SdkDll = 'C:\Games\SMXConfig\SMX.dll',
    [string]$PythonExe = 'python.exe',
    [string]$BackupRoot = (Join-Path $env:LOCALAPPDATA 'StepManiaX\AnimationBackups'),
    [switch]$AllowMissingRollback
)

Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Stop'

if ($PSVersionTable.PSEdition -ne 'Desktop' -or [IntPtr]::Size -ne 4) {
    throw 'Run this script with 32-bit Windows PowerShell (SysWOW64\WindowsPowerShell\v1.0\powershell.exe).'
}

function Assert-GameClosed {
    if (Get-Process -Name ITGMania,StepMania -ErrorAction SilentlyContinue) {
        throw 'Close ITGMania or StepMania before accessing the pad SDK.'
    }
}

function Get-FileSha256([string]$Path) {
    if (Test-Path -LiteralPath $Path -PathType Leaf) {
        return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    }
    return $null
}

function Read-PadState {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    do {
        $info = [LegacySmx]::ReadInfo($padIndex)
        if ($info[0] -ne 0) {
            $firmware = [BitConverter]::ToUInt16($info, 34)
            if ($firmware -lt 5) {
                throw "P$Pad firmware $firmware is outside this command's supported upload path."
            }
            $config = New-Object byte[] ([LegacySmx]::ConfigSize)
            if ([LegacySmx]::SMX_GetConfig($padIndex, $config)) {
                return [pscustomobject]@{ Info = $info; Firmware = $firmware; Config = $config }
            }
        }
        Start-Sleep -Milliseconds 100
    } while ($timer.Elapsed.TotalSeconds -lt 12)
    throw 'The selected pad did not connect with readable settings within 12 seconds.'
}

function Show-PadState($State) {
    $rgb = [LegacySmx]::StripOffset
    $color = '#{0:X2}{1:X2}{2:X2}' -f $State.Config[$rgb], $State.Config[($rgb + 1)], $State.Config[($rgb + 2)]
    $pressedMode = $State.Config[[LegacySmx]::FlagsOffset] -band [LegacySmx]::UsePressedAnimation
    $mode = if ($pressedMode) { 'GIF Animations' } else { 'Panel Colors' }
    $mask = [BitConverter]::ToUInt16($State.Config, [LegacySmx]::AutoLightMaskOffset)
    "P$Pad firmware $($State.Firmware), $mode mode, underglow $color, all nine lit $(($mask -band 0x1FF) -eq 0x1FF)."
}

function Save-Cache([string]$Path, [byte[]]$Bytes, [string]$OriginalHash) {
    $staged = "$Path.$([Guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.Directory]::CreateDirectory((Split-Path -Parent $Path)) | Out-Null
        [IO.File]::WriteAllBytes($staged, $Bytes)
        if ([string](Get-FileSha256 $Path) -ne $OriginalHash) {
            throw 'The animation cache changed during upload. Resolve the cache with the saved candidate.'
        }
        if ($OriginalHash) {
            [IO.File]::Replace($staged, $Path, [NullString]::Value)
        } else {
            [IO.File]::Move($staged, $Path)
        }
    } finally {
        if (Test-Path -LiteralPath $staged -PathType Leaf) { Remove-Item -LiteralPath $staged }
    }
}

$padIndex = $Pad - 1
$slotIndex = if ($Slot -eq 'Pressed') { 1 } else { 0 }
$slotFile = if ($slotIndex -eq 1) { 'pressed.gif' } else { 'released.gif' }
$otherFile = if ($slotIndex -eq 1) { 'released.gif' } else { 'pressed.gif' }
$animationFolder = Join-Path $env:APPDATA "StepManiaX\Animations\Pad$Pad"
$cached = Join-Path $animationFolder $slotFile
$companion = Join-Path $animationFolder $otherFile

$library = (Get-Item -LiteralPath $SdkDll).FullName
$bindings = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'LegacySmx.cs'))
Add-Type -TypeDefinition $bindings.Replace('__SMX_LIBRARY__', $library.Replace('"', '""'))
[LegacySmx]::CheckVersion()

if ($Action -ne 'Status') {
    if (!$Gif) { throw 'Specify the device GIF with -Gif.' }
    $gifPath = (Get-Item -LiteralPath $Gif).FullName
    $gifHash = Get-FileSha256 $gifPath
    if ($ExpectedSha256 -and $gifHash -ne $ExpectedSha256) { throw 'The GIF SHA-256 does not match the expected hash.' }
    & $PythonExe (Join-Path $PSScriptRoot 'smx_animation.py') validate $gifPath
    if ($LASTEXITCODE -ne 0) { throw 'GIF validation failed.' }
    $gifBytes = [IO.File]::ReadAllBytes($gifPath)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $loadedHash = [BitConverter]::ToString($sha.ComputeHash($gifBytes)).Replace('-', '')
    } finally {
        $sha.Dispose()
    }
    if ($loadedHash -ne $gifHash) { throw 'The GIF changed during validation.' }
    [LegacySmx]::Prepare($gifBytes, $padIndex, $slotIndex)
    "Prepared P$Pad $Slot GIF in memory, SHA-256 $gifHash."
}
if ($Action -eq 'Validate') { return }

Assert-GameClosed
$mutex = New-Object Threading.Mutex($false, 'Global\ThraxOS.SmxAnimation')
$locked = $false
$backup = $null
$uploadStarted = $false
$uploadFinished = $false
try {
    try {
        $locked = $mutex.WaitOne(0)
    } catch [Threading.AbandonedMutexException] {
        $locked = $true
    }
    if (!$locked) { throw 'Another StepManiaX terminal operation is in progress.' }

    Assert-GameClosed
    [LegacySmx]::Connect()
    try {
        $before = Read-PadState
        Show-PadState $before
        if ($Action -eq 'Status') { return }

        $beforeHash = Get-FileSha256 $cached
        $companionHash = Get-FileSha256 $companion
        if (!$beforeHash -and !$AllowMissingRollback) {
            throw "No cached $slotFile to restore. Use -AllowMissingRollback only if the owner accepts losing the current effect."
        }
        $expected = [byte[]]$before.Config.Clone()
        $flags = [LegacySmx]::FlagsOffset
        if ($PlaybackMode -eq 'PanelColors') {
            $expected[$flags] = $expected[$flags] -band (0xFF -bxor [LegacySmx]::UsePressedAnimation)
        } elseif ($PlaybackMode -eq 'GifAnimations' -or $slotIndex -eq 1) {
            $expected[$flags] = $expected[$flags] -bor [LegacySmx]::UsePressedAnimation
        }
        if ($Underglow) {
            $offset = [LegacySmx]::StripOffset
            for ($channel = 0; $channel -lt 3; ++$channel) {
                $expected[($offset + $channel)] = [Convert]::ToByte($Underglow.Substring(1 + 2 * $channel, 2), 16)
            }
        }

        $stamp = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmssZ')
        $backup = Join-Path $BackupRoot "$stamp-P$Pad-$Slot-$([Guid]::NewGuid().ToString('N').Substring(0, 8))"
        $backup = (New-Item -ItemType Directory -Path $backup).FullName
        foreach ($file in @($cached, $companion)) {
            if (Test-Path -LiteralPath $file -PathType Leaf) {
                Copy-Item -LiteralPath $file -Destination $backup
            }
        }
        if ((Get-FileSha256 (Join-Path $backup $slotFile)) -ne $beforeHash -or
            (Get-FileSha256 (Join-Path $backup $otherFile)) -ne $companionHash) {
            throw 'The backed-up GIFs do not match the original cache.'
        }
        [IO.File]::WriteAllBytes((Join-Path $backup 'candidate.gif'), $gifBytes)
        [IO.File]::WriteAllBytes((Join-Path $backup 'before-config.bin'), $before.Config)
        [IO.File]::WriteAllBytes((Join-Path $backup 'expected-config.bin'), $expected)
        "Saved rollback files in $backup"

        Assert-GameClosed
        if ([LegacySmx]::SMX_GetInputState($padIndex) -ne 0) { throw 'The selected pad is currently pressed.' }
        $priorErrors = [LegacySmx]::DeviceErrors
        $priorTimeouts = [LegacySmx]::Timeouts
        $uploadStarted = $true
        [LegacySmx]::BeginUpload($padIndex)
        $timer = [Diagnostics.Stopwatch]::StartNew()
        $milestone = -25
        do {
            Start-Sleep -Milliseconds 250
            if ([LegacySmx]::DeviceErrors -ne $priorErrors -or
                ![LegacySmx]::BytesEqual([LegacySmx]::ReadInfo($padIndex), $before.Info)) {
                throw 'The pad connection changed during upload.'
            }
            $progress = [LegacySmx]::Progress
            if ($progress -ge ($milestone + 25)) {
                $milestone = [int]([Math]::Floor($progress / 25) * 25)
                "P$Pad $Slot GIF upload $progress%."
            }
        } while ($progress -lt 100 -and $timer.Elapsed.TotalSeconds -lt 75)
        if ($progress -ne 100) { throw 'The SDK upload did not complete within 75 seconds.' }
        $uploadFinished = $true
        if ([LegacySmx]::Timeouts -ne $priorTimeouts) {
            Write-Warning 'The SDK retried USB commands before reporting completion.'
        }
        Save-Cache $cached $gifBytes $beforeHash

        if (![LegacySmx]::BytesEqual($before.Config, $expected)) {
            Assert-GameClosed
            $now = Read-PadState
            if (![LegacySmx]::BytesEqual($before.Config, $now.Config) -or
                ![LegacySmx]::BytesEqual($before.Info, $now.Info)) {
                throw 'The live pad or its settings changed during upload. The requested settings were skipped.'
            }
            [LegacySmx]::SMX_SetConfig($padIndex, $expected)
            Start-Sleep -Seconds 3
        }
    } finally {
        [LegacySmx]::SMX_Stop()
    }

    # SetConfig optimistically updates its cache. Verify from a fresh connection.
    Assert-GameClosed
    [LegacySmx]::Connect()
    try {
        $after = Read-PadState
        if (![LegacySmx]::BytesEqual($before.Info, $after.Info) -or
            ![LegacySmx]::BytesEqual($after.Config, $expected)) {
            throw 'Fresh hardware readback differs from the expected pad or settings.'
        }
        Show-PadState $after
    } finally {
        [LegacySmx]::SMX_Stop()
    }
    if ((Get-FileSha256 $cached) -ne $gifHash -or (Get-FileSha256 $companion) -ne $companionHash) {
        throw 'The installed cache or companion slot failed its hash check.'
    }
    'Upload completed. Hardware settings and cached GIF hashes verified. Check the moving effect on the pad.'
} catch {
    if ($uploadFinished) {
        Write-Warning 'The SDK completed the animation transfer. A later cache or settings check failed.'
    } elseif ($uploadStarted) {
        Write-Warning 'The upload may have written part of the animation. Check the pad before retrying.'
    }
    if ($backup) { Write-Warning "Use the rollback files in $backup to diagnose or restore." }
    throw
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
