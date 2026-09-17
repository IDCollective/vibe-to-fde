# Getting started

This is for anyone who has vibe-coded something real but has not used a terminal on purpose before. It walks through everything you need, in order, with no assumed knowledge.

## What you need

1. **Claude Code, installed and signed in.** Get it at [code.claude.com](https://code.claude.com). Claude Code is Claude that lives in your terminal and can read and edit the files in a folder, which is what this plugin runs inside of.
2. **Access to this repository on GitHub.** If it is public, you already have it, nothing to ask for. If whoever set you up shared a private repository instead, they need to add you as a collaborator before you can install the plugin; ask them if you are not sure which kind it is.
3. **Python 3 on your machine.** Macs and most setups already have this. If you are not sure, you will find out in the steps below, and the repo owner can help if it is missing.

## What a terminal is

A terminal is a plain text window where you type commands instead of clicking icons. It looks old-fashioned, but it is how tools like Claude Code get access to the files in a folder on your computer. You will only need to type a couple of short things into it, copied exactly as shown below.

**On a Mac:** press Cmd+Space to open Spotlight, type "Terminal," and press Enter. A window with a blinking cursor opens. That is it.

**On Windows:** open the Start menu, type "Windows Terminal" (or "PowerShell" if that is not installed), and press Enter.

## The one idea to understand

Claude Code works inside whichever folder you open it in. So before you type `claude`, you need your terminal to be sitting inside your build's folder, the same folder where your code lives.

The command that moves a terminal into a folder is `cd` (short for "change directory"). The easiest way to use it without typing a long path by hand: type `cd `, leave a space after it, then drag your build's folder from Finder or File Explorer straight into the terminal window. The full path pastes itself in. Then press Enter, and finally type:

```
claude
```

That starts Claude Code, now working inside your build's folder.

## Installing the plugin, once

You only need to do this once per machine. Inside a terminal (anywhere is fine for this part):

```
claude
/plugin marketplace add <github-owner>/vibe-to-fde
/plugin install vibe-to-fde@vibe-to-fde
```

Replace `<github-owner>` with the actual GitHub username of whoever owns this repo; they will tell you what to put there. Do not type the angle brackets themselves, they are just marking the part you swap out.

## Starting

Once the plugin is installed and you are inside your build's folder (see "the one idea to understand" above), run:

```
/vibe-to-fde:start
```

Expect one question at a time. The only thing it truly needs is where your code lives; everything else, you can freely say "not sure" and it will look in the code for you.

## The commands, in order

- `/vibe-to-fde:start`, register your build and get oriented.
- `/vibe-to-fde:analyze <build>`, breaks down your code in plain language, then field terms, with a clickable map.
- `/vibe-to-fde:gaps <build>`, finds what a production version would need that a demo usually skips.
- `/vibe-to-fde:portfolio <build>`, turns all of that into documents you could show an interviewer.
- `/vibe-to-fde:explain <thing>`, explains any single term or piece of the map further, anytime.
- `/vibe-to-fde:next`, always safe to run, tells you exactly what to do next if you ever lose track.

## Where your files show up

Everything the plugin writes lands under your build's folder, under a `docs/<build>/` folder it creates:

- `docs/<build>/map.html`, a clickable map of your build. Find it in your file browser and double-click it, it opens in your web browser.
- `docs/<build>/BREAKDOWN.md` and later `docs/<build>/GAPS.md`, plain readable text. Open either in any text editor, or view them right on GitHub if you push your code there.

## If something goes wrong

Copy the exact error text you see and send it to the repo owner; that is the fastest way for them to help. `/vibe-to-fde:next` is always safe to run if you are not sure what to do next. And nothing this plugin does can delete or change your code: it only ever adds new files under `.fde/` and `docs/` inside your build's folder.

## One more thing

This is an early version of the plugin. If something feels confusing, slow, or wrong, that is useful information, not a bother, tell the repo owner. Your feedback shapes what the next version looks like.

## How to read what the coach says

Lines that start with **Working:** are the coach telling you what it is doing in the background (reading your code, drawing the map). You do not need to respond to those. Plain paragraphs are teaching. Anything that starts with **Your turn:** is a question or an action for you, and it is always the last thing in the message. If a message ends with **Nothing needed from you yet**, just wait.
