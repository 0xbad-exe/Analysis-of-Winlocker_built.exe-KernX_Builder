using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Windows.Forms;

// Token: 0x02000004 RID: 4
internal static class KeyboardHook  // was FF076310
{
	// Token: 0x0600001B RID: 27
	[DllImport("user32.dll", CharSet = CharSet.Auto, EntryPoint = "SetWindowsHookEx", SetLastError = true)]
	private static extern IntPtr SetWindowsHookEx(int idHook, KeyboardHook.LowLevelKeyboardProc callback, IntPtr moduleHandle, uint threadId);  // was B2AFE6A1

	// Token: 0x0600001C RID: 28
	[DllImport("user32.dll", CharSet = CharSet.Auto, EntryPoint = "UnhookWindowsHookEx", SetLastError = true)]
	[return: MarshalAs(UnmanagedType.Bool)]
	private static extern bool UnhookWindowsHookEx(IntPtr hookHandle);  // was 98BB2703

	// Token: 0x0600001D RID: 29
	[DllImport("user32.dll", CharSet = CharSet.Auto, EntryPoint = "CallNextHookEx", SetLastError = true)]
	private static extern IntPtr CallNextHookEx(IntPtr hookHandle, int nCode, IntPtr wParam, IntPtr lParam);  // was 9B27D12E

	// Token: 0x0600001E RID: 30
	[DllImport("kernel32.dll", CharSet = CharSet.Auto, EntryPoint = "GetModuleHandle", SetLastError = true)]
	private static extern IntPtr GetModuleHandle(string moduleName);  // was 5D1B9A1D

	// Token: 0x0600001F RID: 31 RVA: 0x0016D998 File Offset: 0x0016BD98
	public static void Install()  // was 6EB74C3F
	{
		if (CallProxy.Targets[41 /*IntPtr !=*/](KeyboardHook.hookHandle, CallProxy.Targets[243 /*IntPtr.Zero*/]()))
		{
			return;
		}
		try
		{
			KeyboardHook.hookHandle = KeyboardHook.SetHook(KeyboardHook.hookDelegate);
		}
		catch (Exception ex)
		{
			Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("keyboard hook failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
		}
	}

	// Token: 0x06000020 RID: 32 RVA: 0x0016BB48 File Offset: 0x00169F48
	public static void Uninstall()  // was 8BAA6FAF
	{
		if (CallProxy.Targets[165 /*IntPtr ==*/](KeyboardHook.hookHandle, CallProxy.Targets[243 /*IntPtr.Zero*/]()))
		{
			return;
		}
		KeyboardHook.UnhookWindowsHookEx(KeyboardHook.hookHandle);
		KeyboardHook.hookHandle = CallProxy.Targets[243 /*IntPtr.Zero*/]();
	}

	// Token: 0x06000021 RID: 33 RVA: 0x0016DA34 File Offset: 0x0016BE34
	private static IntPtr SetHook(KeyboardHook.LowLevelKeyboardProc callback)  // was 4B3CD112
	{
		IntPtr hook;
		using (Process process = CallProxy.Targets[363 /*Process.GetCurrentProcess*/]())
		{
			using (ProcessModule processModule = CallProxy.Targets[397 /*Process.MainModule*/](process))
			{
				hook = KeyboardHook.SetWindowsHookEx(13, callback, KeyboardHook.GetModuleHandle((processModule != null) ? ProcessModuleShim.GetModuleName(processModule) : null), 0U);
			}
		}
		return hook;
	}

	// Token: 0x06000022 RID: 34 RVA: 0x0016DADC File Offset: 0x0016BEDC
	private static IntPtr HookProc(int nCode, IntPtr wParam, IntPtr lParam)  // was C000B694
	{
		if (nCode >= 0 && (CallProxy.Targets[165 /*IntPtr ==*/](wParam, CallProxy.Targets[267 /*new IntPtr*/](256)) || CallProxy.Targets[165 /*IntPtr ==*/](wParam, CallProxy.Targets[267 /*new IntPtr*/](260))) && KeyboardHook.ShouldBlock(MarshalShim.ReadInt32(lParam)))
		{
			return CallProxy.Targets[267 /*new IntPtr*/](1);
		}
		return KeyboardHook.CallNextHookEx(KeyboardHook.hookHandle, nCode, wParam, lParam);
	}

	// Token: 0x06000023 RID: 35 RVA: 0x0016DB78 File Offset: 0x0016BF78
	private static bool ShouldBlock(int virtualKey)  // was B897359E
	{
		bool altDown = (CallProxy.Targets[235 /*Control.ModifierKeys*/]() & Keys.Alt) > Keys.None;
		bool ctrlDown = (CallProxy.Targets[235 /*Control.ModifierKeys*/]() & Keys.Control) > Keys.None;
		return virtualKey == 16 || virtualKey == 160 || virtualKey == 161 || (virtualKey == 91 || virtualKey == 92) || (virtualKey == 9 && altDown) || (virtualKey == 115 && altDown) || (virtualKey == 27 && altDown) || (virtualKey == 27 && ctrlDown);
	}

	// Token: 0x04000015 RID: 21
	private const int WhKeyboardLl = 13;  // was CD18703F

	// Token: 0x04000016 RID: 22
	private const int WmKeyDown = 256;  // was D51A35B8

	// Token: 0x04000017 RID: 23
	private const int WmSysKeyDown = 260;  // was 7C956630

	// Token: 0x04000018 RID: 24
	private const int VkShift = 16;  // was 0B9E9581

	// Token: 0x04000019 RID: 25
	private const int VkLShift = 160;  // was 67B2DC93

	// Token: 0x0400001A RID: 26
	private const int VkRShift = 161;  // was C2AB0686

	// Token: 0x0400001B RID: 27
	private const int VkTab = 9;  // was 6080BBAC

	// Token: 0x0400001C RID: 28
	private const int VkEscape = 27;  // was EDB979AB

	// Token: 0x0400001D RID: 29
	private const int VkLWin = 91;  // was 0C89CE29

	// Token: 0x0400001E RID: 30
	private const int VkRWin = 92;  // was E436E9A7

	// Token: 0x0400001F RID: 31
	private const int VkF4 = 115;  // was 8B0D37BC

	// Token: 0x04000020 RID: 32
	private static readonly KeyboardHook.LowLevelKeyboardProc hookDelegate = new KeyboardHook.LowLevelKeyboardProc(KeyboardHook.HookProc);  // was 5A185D10

	// Token: 0x04000021 RID: 33
	private static IntPtr hookHandle = CallProxy.Targets[243 /*IntPtr.Zero*/]();  // was 430B8280

	// Token: 0x02000005 RID: 5
	// (Invoke) Token: 0x06000026 RID: 38
	private delegate IntPtr LowLevelKeyboardProc(int nCode, IntPtr wParam, IntPtr lParam);  // was 4B859C2E
}
