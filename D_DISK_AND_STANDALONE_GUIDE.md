# D Disk and Standalone Entry Guide

This guide covers two things:

1. All data and downloads should go to D disk as much as possible
2. Three desktop shortcuts should be usable as daily independent applications

## 1. D Disk Storage Convention

All downloads, cache, output, logs, temp files, workspace, write to following directories first:

- `D:\mysoftware\thedouyin\deploy-stack\state`
- `D:\mysoftware\thedouyin\deploy-stack\data`
- `D:\mysoftware\thedouyin\deploy-stack\logs`

If new download directories are added later, default to D disk, do not write back to C disk user directory.

## 2. Three Independent Entries

Following three shortcuts should be used as "daily independent applications":

- `AstrBot.lnk`
- `OpenClaw Desktop.lnk`
- `Hermes Agent.lnk`

### AstrBot

Purpose:
- Daily chat
- Q&A
- Reminders
- Summaries
- Task entry

Principles:
- Can be used independently without depending on Hermes
- In linked mode, only responsible for entry and display, not heavy logic

### OpenClaw Desktop

Purpose:
- Browser automation
- Web data collection
- Screenshots
- Page verification
- Desktop script execution

Principles:
- Can complete single collection tasks independently without depending on Hermes
- In linked mode, real-time return process, screenshots, results

### Hermes Agent

Purpose:
- Task analysis
- Task decomposition
- Scheduling and orchestration
- Retry control
- Result summary
- Auto evolution

Principles:
- Can independently do analysis and planning without depending on AstrBot
- Expand capabilities through plugins and tools, not lock all logic in one shell

## 3. Linked Mode

When linked, uniformly follow:

`AstrBot` entry -> `Hermes` scheduling -> `OpenClaw` execution -> `Workers` computation and output -> `Memory` accumulation

## 4. Most Important Implementation Principles

1. When used independently, three entries must each have their own "default capabilities"
2. In linked mode, Hermes is the only brain
3. Downloads and cache do not go back to C disk, write to D disk uniformly
4. Every task must be trackable, reviewable, reusable