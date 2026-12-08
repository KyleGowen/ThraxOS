using System;
using System.Runtime.InteropServices;
using System.Threading;

// ABI from the Step Revolution 2020-04-03-01 SDK tag, sdk/SMX.h and
// sdk/Windows/SMXPanelAnimation{,Upload}.h. The loader substitutes the installed DLL path.
public static class LegacySmx
{
    private const string Library = @"__SMX_LIBRARY__";
    public const int ConfigSize = 250;
    public const int FlagsOffset = 2;
    public const byte UsePressedAnimation = 1;
    public const int StripOffset = 50;
    public const int AutoLightMaskOffset = 53;
    private static int progress = -1;
    private static int deviceErrors;
    private static int timeouts;

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void UpdateCallback(int pad, int reason, IntPtr user);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void LogCallback(IntPtr message, IntPtr user);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
    private delegate void UploadCallback(int percent, IntPtr user);

    private static readonly UpdateCallback Update = (pad, reason, user) => {};
    private static readonly UploadCallback OnUpload = (percent, user) => Volatile.Write(ref progress, percent);
    private static readonly LogCallback OnLog = (pointer, user) =>
    {
        // SDK logs can contain USB paths and serials. Count relevant events in memory.
        string message = Marshal.PtrToStringAnsi(pointer) ?? "";
        if (message.StartsWith("Device error:", StringComparison.Ordinal) ||
            message.StartsWith("Error opening device:", StringComparison.Ordinal))
            Interlocked.Increment(ref deviceErrors);
        if (message.StartsWith("Command timed out", StringComparison.Ordinal))
            Interlocked.Increment(ref timeouts);
    };

    public static int Progress { get { return Volatile.Read(ref progress); } }
    public static int DeviceErrors { get { return Volatile.Read(ref deviceErrors); } }
    public static int Timeouts { get { return Volatile.Read(ref timeouts); } }

    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    private static extern IntPtr SMX_Version();
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    private static extern void SMX_Start(UpdateCallback callback, IntPtr user);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    public static extern void SMX_Stop();
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    private static extern void SMX_SetLogCallback(LogCallback callback, IntPtr user);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    private static extern void SMX_GetInfo(int pad, [Out] byte[] info);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    [return: MarshalAs(UnmanagedType.I1)]
    public static extern bool SMX_GetConfig(int pad, [Out] byte[] config);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    public static extern void SMX_SetConfig(int pad, byte[] config);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    public static extern ushort SMX_GetInputState(int pad);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    [return: MarshalAs(UnmanagedType.I1)]
    private static extern bool SMX_LightsAnimation_Load(byte[] gif, int length, int pad, int slot, out IntPtr error);
    [DllImport(Library, CallingConvention = CallingConvention.Cdecl)]
    private static extern void SMX_LightsUpload_BeginUpload(int pad, UploadCallback callback, IntPtr user);

    public static void CheckVersion()
    {
        if (Marshal.PtrToStringAnsi(SMX_Version()) != "2020-04-03-01")
            throw new InvalidOperationException("Expected the installed 32-bit SMX.dll build 2020-04-03-01.");
    }

    public static void Prepare(byte[] gif, int pad, int slot)
    {
        IntPtr error;
        if (!SMX_LightsAnimation_Load(gif, gif.Length, pad, slot, out error))
            throw new InvalidOperationException("SDK rejected the GIF: " + Marshal.PtrToStringAnsi(error));
    }

    public static void Connect()
    {
        SMX_SetLogCallback(OnLog, IntPtr.Zero);
        SMX_Start(Update, IntPtr.Zero);
    }

    public static byte[] ReadInfo(int pad)
    {
        // bool, 33-byte serial, and uint16 firmware. Keep the identity in memory.
        byte[] info = new byte[36];
        SMX_GetInfo(pad, info);
        return info;
    }

    public static void BeginUpload(int pad)
    {
        Volatile.Write(ref progress, -1);
        SMX_LightsUpload_BeginUpload(pad, OnUpload, IntPtr.Zero);
    }

    public static bool BytesEqual(byte[] left, byte[] right)
    {
        if (left.Length != right.Length) return false;
        for (int i = 0; i < left.Length; ++i)
            if (left[i] != right[i]) return false;
        return true;
    }
}
