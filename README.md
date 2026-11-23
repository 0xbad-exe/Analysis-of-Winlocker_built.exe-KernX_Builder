`# Introduction

If you're reading this, there's a good chance you're here for one of two reasons.

First, you're interested in malware analysis and reverse engineering. Or, perhaps, you've found yourself dealing with the unfortunate consequences of file encryption.

Either way, you're welcome here. Feel free to explore this repository and dig into whatever you find interesting. Hopefully, you'll find what you're looking for.

## Table of Contents

- [The Backstory](#the-backstory)
- [KerneX builder](#general-Information-KerneX-builder)
- [Winlocker_built.exe](#general-Information)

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

At this point, the main form has completed its initial setup. The video window (if available), debugger check, mutex, victim identification, cipher initialization, countdown timer, keyboard hook, and event handlers have all been addressed.

There is still plenty to investigate, particularly how the registered handlers interact with the encryption routine and what happens when the countdown expires.
