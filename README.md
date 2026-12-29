# Biesse Rover 336 Playground

Just having fun with an old Biesse Rover 336 CNC machine.

Hardware exploration, reverse engineering, software experiments, and whatever comes next.

## The Machine

- Biesse Rover 336
- Year: 2000
- Original control system: Biesse XNC

## What's Here

- Technical documentation and datasheets
- Hardware photographs and component identification
- Original control system research
- RS485 communication experiments
- Electrical and mechanical investigations
- Software development and experiments

## Project Authors

- Sergey — Hardware, engineering and experimentation.
- Andrii Trykhlieb — Engineering, software development and experimentation.

## Project Philosophy

No fixed goals. No deadlines. No predetermined outcome.

Just engineering for fun.

## Two Weeks Later — November 30, 2026

### CRACKED! CNI SIR88

Proprietary SIR88 protocol reverse-engineered.

![SIR88 Control Panel](SIR88-Protocol-Reverse-Engineering/SIR88_Control_Panel.png)

### Video Demonstration

https://github.com/user-attachments/assets/33c710a2-42e3-4f62-ba7d-ce1c4f124e2a

[▶ Watch on TikTok](https://vt.tiktok.com/ZSsH58crL/)

## December 5, 2026 — MECHATROLINK-I: The Next Challenge

Starting a new adventure — developing our own MECHATROLINK-I controller for the original Yaskawa SGDB servo drives.

The first steps: protocol research, command definitions, firmware planning, and a diagnostic GUI prototype.

Just the beginning.

![MECHATROLINK-I Diagnostic Panel v1.0](MECHATROLINK-I/v1.0/MECHATROLINK_V1.0.png)

## December 21, 2026 — They're Talking. Almost.

Raspberry Pi Pico successfully communicates with all four original Yaskawa SGDB servo drives over MECHATROLINK-I.

Each drive responds to its own address, while nonexistent devices remain silent. However, every command still receives the same NOP (`0x00`) response.

Quite a conversation.

## December 28, 2026 — Finally, CONNECT!

After numerous experiments, we successfully established communication at the MECHATROLINK-I application layer.

Received a confirmed `0x0E` response. Identification data, operating parameters, and EEPROM parameter data were retrieved and saved from all four servo drives.

## December 29, 2026 — Bringing a Dinosaur Back to Life

The original Biesse computer has been repaired and successfully booted with its original XNC software.

And inside — a whopping **8 GB solid-state drive!** Pretty cool!

And a hello to [EsterSpS back in 2016](https://en.cncarena.com/forum/thread/310574-biesse-rover-336-xnc-1-2-software/) — ten years later, this old machine is still getting some love!

## December 29, 2026 — Why Make Software Do What Hardware Can?

Until now, our Raspberry Pi Pico was essentially acting as a digital oscilloscope, capturing signals at 40 MHz and heroically decoding Manchester encoding in software.

A complete exchange with a single servo drive took approximately 1500 µs, with only 2000 µs available per communication cycle.

And we have four drives. The math was unforgiving.

We are now moving Manchester decoding to the dedicated PIO hardware of the same RP2040 microcontroller.

The immediate goal is four drives within a 2 ms cycle. Ideally, up to 14 devices, matching industrial MECHATROLINK-I controllers.

No deadlines. Just engineering curiosity that has gone slightly out of control.
