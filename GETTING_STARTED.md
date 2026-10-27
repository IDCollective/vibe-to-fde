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

## What you are building toward

Andrew Ng, writing for DeepLearning.AI's The Batch, describes four areas of skill every AI engineer needs now: building and deploying AI applications, software engineering fundamentals, using coding agents well, and shaping the build. Every phase of this plugin exercises one or more of them, on purpose. You don't need to memorize the four areas before you start; the coach will point at them as they come up. If you want to read the source directly, it's at https://www.deeplearning.ai/the-batch/the-ai-engineering-skills-map.

## Two windows: the terminal and the learning page

You'll have two things open during a session, and they work together. The terminal is where you talk to the coach: you type answers, ask questions, and approve changes. The learning page (called "the hub") opens in your browser once the first analysis finishes; that's where the actual lessons live, one card per piece of your build, with the real code, a plain-words explanation, and a "Check yourself" question to check you've got it.

The rhythm is the same, card after card: you read the card on the page, you answer its Check yourself question in the terminal, the coach replies and names the next card, you click Next. The page remembers which card you're on, and `/vibe-to-fde:next` remembers which phase you're in, so you can stop and come back without losing your place.

### If you would rather work inside your code editor

You do not have to use a bare terminal. Claude Code also runs inside VS Code and Cursor as an extension, in a side panel next to your files, and many people find that easier to read and type in. Everything in this guide works the same there: the plugin installs the same way, the commands are the same, and the learning page still opens in your browser. Open the folder of your build in the editor, open the Claude Code panel, and type `/vibe-to-fde:start`. The only difference is where the conversation appears. If you start in the terminal and switch to the editor later, nothing is lost; your progress lives in files inside your build folder, not in the window.

## The one idea to understand

Claude Code works inside whichever folder you open it in. So before you type `claude`, you need your terminal to be sitting inside your build's folder, the same folder where your code lives.

The command that moves a terminal into a folder is `cd` (short for "change directory"). The easiest way to use it without typing a long path by hand: type `cd `, leave a space after it, then drag your build's folder from Finder (Mac) or File Explorer (Windows) straight into the terminal window; this drag-and-drop trick works in Windows Terminal too. The full path pastes itself in. Then press Enter, and finally type:

```
claude
```

That starts Claude Code, now working inside your build's folder.

## Installing the plugin, once

You only need to do this once per machine. Inside a terminal (anywhere is fine for this part):

```
claude
/plugin marketplace add dominiquecharlie/vibe-to-fde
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
- `/vibe-to-fde:review`, anytime, from the folder of anything you built, including things you built at work with what the coach taught you: a whole-project review of what you made and what to change, then an open conversation about it. One caution: the folder it reads is sent to Anthropic's API like any Claude Code session, so for employer code check the policy first, or say `describe` and review from a written description instead.
- `/vibe-to-fde:interview`, anytime, a mock interview built from your own builds and the questions you have been asking the coach. Add `fundamentals` for Python, statistics, ML, and SQL, or a single term to drill one topic.

## Where your files show up

Everything the plugin writes lands under your build's folder, under a `docs/<build>/` folder it creates:

- `docs/<build>/index.html`, the learning page (the hub). This is where the lessons live: Overview, a card-by-card tour, gaps, your portfolio, and terms. Find it in your file browser and double-click it, it opens in your web browser. Coming back later? Reopen this same file.
- `docs/<build>/map.html`, a clickable map of your build, kept for the portfolio and for GitHub.
- `docs/<build>/BREAKDOWN.md` and later `docs/<build>/GAPS.md`, plain readable text. Open either in any text editor, or view them right on GitHub if you push your code there.

## If something goes wrong

Copy the exact error text you see and send it to the repo owner; that is the fastest way for them to help. `/vibe-to-fde:next` is always safe to run if you are not sure what to do next. And nothing this plugin does can delete or change your code: it only ever adds new files under `.fde/` and `docs/` inside your build's folder.

## One more thing

This is an early version of the plugin. If something feels confusing, slow, or wrong, that is useful information, not a bother, tell the repo owner. Your feedback shapes what the next version looks like.

## How to read what the coach says

Lines that start with **Working:** are the coach telling you what it is doing in the background (reading your code, drawing the map). You do not need to respond to those. Plain paragraphs are teaching. Anything that starts with **Your turn:** is a question or an action for you, and it is always the last thing in the message. If a message ends with **Nothing needed from you yet**, just wait.
