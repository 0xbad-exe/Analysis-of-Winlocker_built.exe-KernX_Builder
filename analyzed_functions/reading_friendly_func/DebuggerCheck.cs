using System;

// Token: 0x02000252 RID: 594
internal static class DebuggerCheck  // was 990E86A5
{
	// Token: 0x060005E8 RID: 1512 RVA: 0x00168BD8 File Offset: 0x00166FD8
	internal static bool IsDebuggerAttached()  // was CF1DAB88
	{
		uint maskedConstant = 3022931236U;
		object[] targets = CallProxy.Targets;
		maskedConstant &= 1644351749U;
		int proxyIndex = (int)(maskedConstant + 3757948914U);
		maskedConstant = 1554119338U + maskedConstant;
		return targets[proxyIndex]();
	}
}
