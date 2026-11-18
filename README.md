# Introduction

If you're reading this, there's a good chance you're here for one of two reasons.

First, you're interested in malware analysis and reverse engineering. Or, perhaps, you've found yourself dealing with the unfortunate consequences of file encryption.

Either way, you're welcome here. Feel free to explore this repository and dig into whatever you find interesting. Hopefully, you'll find what you're looking for.

## Table of Contents

- [The Backstory](#the-backstory)
- [KerneX builder](#General-Information-KerneX-builder)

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

<img width="719" height="522" alt="Screenshot_252" src="https://github.com/user-attachments/assets/2cb77468-e6a8-4277-9ca5-6eb2729d4415" />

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

<img width="749" height="496" alt="Screenshot_251" src="https://github.com/user-attachments/assets/f458214e-a920-4058-a76f-1b8bf7442d71" />


### Initial Assumptions

Looking at the interface and available functionality, it already becomes difficult to associate this software with a supposed zero-day exploitation tool.

There is nothing immediately suggesting that this is a sophisticated vulnerability exploitation framework designed to achieve zero-click RCE through Telegram.

Instead, the available functionality points towards something rather different.

However, appearances can be misleading. The builder's interface doesn't necessarily reveal everything happening under the hood. Could some exploitation functionality still be hidden somewhere inside?

Who knows? At this stage of the investigation, that was still an open question.
