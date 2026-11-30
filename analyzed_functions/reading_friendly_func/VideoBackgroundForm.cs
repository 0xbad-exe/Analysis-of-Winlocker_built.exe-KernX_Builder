using System;
using System.Runtime.CompilerServices;
using System.Windows.Forms;

// Token: 0x0200001F RID: 31
internal sealed class VideoBackgroundForm : Form  // was 29ABA196
{
	// Token: 0x06000115 RID: 277 RVA: 0x0016C444 File Offset: 0x0016A844
	public VideoBackgroundForm()
	{
		CallProxy.Targets[168 /*Form..ctor*/](this);
		CallProxy.Targets[242 /*FormBorderStyle=*/](this, FormBorderStyle.None);
		CallProxy.Targets[319 /*StartPosition=*/](this, FormStartPosition.Manual);
		CallProxy.Targets[293 /*ShowInTaskbar=*/](this, false);
		CallProxy.Targets[210 /*BackColor=*/](this, CallProxy.Targets[59]());
		CallProxy.Targets[223 /*TopMost=*/](this, true);
		CallProxy.Targets[294 /*Bounds=*/](this, CallProxy.Targets[310 /*Screen.Bounds*/](CallProxy.Targets[76 /*Screen.PrimaryScreen*/]()));
	}

	// Token: 0x1700001A RID: 26
	// (get) Token: 0x06000116 RID: 278 RVA: 0x0000281F File Offset: 0x00000C1F
	protected override bool ShowWithoutActivation  // was 63889ABD
	{
		get
		{
			return true;
		}
	}

	// Token: 0x1700001B RID: 27
	// (get) Token: 0x06000117 RID: 279 RVA: 0x0016C4FC File Offset: 0x0016A8FC
	protected override CreateParams CreateParams  // was E9837DB1
	{
		get
		{
			object createParams = CallProxy.Targets[91 /*base.CreateParams*/](this);
			CreateParamsShim.SetExStyle(createParams, CreateParamsShim.GetExStyle(createParams) | 134217728);
			return createParams;
		}
	}

	// Token: 0x1700001C RID: 28
	// (get) Token: 0x06000118 RID: 280 RVA: 0x00176F28 File Offset: 0x00175328
	private bool IsPlaying  // was 96BA3005
	{
		get
		{
			if (this.player == null)
			{
				return false;
			}
			bool playing;
			try
			{
				playing = this.player.IsPlaying;
			}
			catch (Exception ex)
			{
				Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("playState failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
				playing = false;
			}
			return playing;
		}
	}

	// Token: 0x06000119 RID: 281 RVA: 0x00176FA4 File Offset: 0x001753A4
	private void CreatePlayer()  // was 311F2AB6
	{
		Program.LogProgress("video player create begin");
		MediaPlayerControl newPlayer = new MediaPlayerControl();
		ControlShim.SetBackColor(newPlayer, CallProxy.Targets[59]());
		ControlShim.SetDock(newPlayer, DockStyle.Fill);
		ControlShim.SetName(newPlayer, "wmpPlayer");
		ControlShim.SetTabIndex(newPlayer, 0);
		MediaPlayerControl playerRef = newPlayer;
		CallProxy.Targets[118 /*Controls*/](this).Add(playerRef);
		playerRef.EndInit();
		this.player = playerRef;
		Program.LogProgress("video player created");
	}

	// Token: 0x0600011A RID: 282 RVA: 0x0016C52C File Offset: 0x0016A92C
	protected override void OnShown(EventArgs e)
	{
		CallProxy.Targets[64 /*base.OnShown*/](this, e);
		CallProxy.Targets[93 /*BeginInvoke*/](this, CallProxy.Targets[284 /*new Action*/](this, ldftn(BeginStartPlayback)));
	}

	// Token: 0x0600011B RID: 283 RVA: 0x00177020 File Offset: 0x00175420
	private void BeginStartPlayback()  // was 75288F85
	{
		VideoBackgroundForm.VideoShownStateMachine stateMachine;
		stateMachine.builder = CallProxy.Targets[36 /*AsyncVoidMethodBuilder.Create*/]();
		stateMachine.form = this;
		stateMachine.state = -1;
		stateMachine.builder.Start<VideoBackgroundForm.VideoShownStateMachine>(ref stateMachine);
	}

	// Token: 0x0600011C RID: 284 RVA: 0x00177064 File Offset: 0x00175464
	private void ApplyPlayerSettings()  // was 1523BC97
	{
		try
		{
			this.player.ApplySettings();
		}
		catch (Exception ex)
		{
			Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("player settings failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
		}
	}

	// Token: 0x0600011D RID: 285 RVA: 0x001770D0 File Offset: 0x001754D0
	private void StartPlayingWatcher()  // was 262B373A
	{
		if (this.playingWatcherTimer != null)
		{
			return;
		}
		object timer = CallProxy.Targets[221 /*new Timer*/]();
		TimerShim.SetInterval(timer, 200);
		this.playingWatcherTimer = timer;
		CallProxy.Targets[256 /*Timer.Tick+=*/](this.playingWatcherTimer, CallProxy.Targets[179 /*new EventHandler*/](this, ldftn(OnWatcherTick)));
		CallProxy.Targets[452 /*Timer.Start*/](this.playingWatcherTimer);
	}

	// Token: 0x0600011E RID: 286 RVA: 0x0016C574 File Offset: 0x0016A974
	private void CheckPlaying()  // was FD09D1A9
	{
		if (!this.IsPlaying)
		{
			return;
		}
		TimerShim.Stop(this.playingWatcherTimer);
		CallProxy.Targets[68 /*Dispose*/](this.playingWatcherTimer);
		this.playingWatcherTimer = null;
		Program.LogProgress("video playing");
	}

	// Token: 0x0600011F RID: 287 RVA: 0x0000288A File Offset: 0x00000C8A
	[CompilerGenerated]
	private void OnWatcherTick(object sender, EventArgs e)  // was 04AE259D
	{
		this.CheckPlaying();
	}

	// Token: 0x04000115 RID: 277
	private const int WsExNoActivate = 134217728;  // was 7FBCC78A

	// Token: 0x04000116 RID: 278
	private const int WatcherIntervalMs = 200;  // was CA8FC420

	// Token: 0x04000117 RID: 279
	private MediaPlayerControl player;  // was 9726F435

	// Token: 0x04000118 RID: 280
	private Timer playingWatcherTimer;  // was 8A1FC592
}
