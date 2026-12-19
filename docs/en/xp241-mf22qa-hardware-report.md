# XP-241 / MF22QA — hardware trial, 2026-12-19

[Português (Brasil)](../pt-br/resultado-xp241-mf22qa.md)

Status: **positive hardware evidence on one XP-241; experimental, not a validated installation procedure**. The initial attempt was inconclusive; later observations are recorded below.

- Input: official MF22QA, RCX SHA-256 `142f6a5e60405dcce8689c793225d65c23d248a05fa2de1fdd78e2fed6b869b1`.
- Offline output: 9,527,587 bytes, RCX SHA-256 `89c57db4f35023892102857379aacc17f2b61be1d0244a3991c4fb90b85060f0`, EFU SHA-256 `8d7e1146d226b5a4611eb4404dd448cabaf7d4d226ea468e2f1f4cfd4fee06aa`. Independent structural and component checks passed; bootloader excluded. Hardware owner reproduced the exact output.
- USB attempt 1: updater reached 99%, reported firmware update incomplete. Device fed/ejected blank, ink-smudged pages between attempts. Actual flash completion unknown.
- USB attempt 2: owner selected retry, updater stalled at 28%. All four normal USB interfaces enumerated with status OK (04b8:1116); Web Config reachable, reports MF22QA; paper indicator lit, power indicator slowly blinking. Windows print queue queried empty at this time. Ink indicator state and physical ink supply not validated for a print test.
- Offline follow-up: the RCX manifest declares ZZ99Z9, but the builder intentionally preserves the application components. Raw byte search finds three remaining MF22QA strings within the payload, in addition to the original manifest occurrence having been replaced. Therefore the Web Config version is not a reliable standalone discriminator between original and modified code. A final updater version-check mismatch is a hypothesis, not an established cause.
- Not validated: actual written flash, execution of hook, cartridge acceptance, persistence, print quality, safe updater completion. Do not retry until the current session is safely ended and evidence reviewed. No public issue/PR claiming compatibility.

## Subsequent observation

After the owner disconnected USB during the stalled retry, the panel showed only the green power indicator. Owner reports a new print operation was accepted: paper was fed, a print-like operation ran, and blank output resulted. The physical black cartridge is reported empty. This is encouraging evidence of print-path acceptance instead of the previous ink-related block, but not evidence of ink deposition, verified hook execution, or persistence. No further dry-print or cleaning test until physical ink is available.

Owner then reported a nozzle-check page produced blue (presumably cyan) and yellow ink only. Black and magenta were not observed; levels and nozzle condition are unknown, and no photo was supplied. This establishes partial real ink output and acceptance of a maintenance print, not full-color or long-term validation. Avoid further cleaning/printing until adequate ink is confirmed.

Subsequent host-side observation: Epson Status Monitor reported all four cartridges unrecognized (black 296/297, colors 296). Timing relative to reboot/cartridge replacement and physical ink LED state are not established. Upstream describes a potential warning-only path even when printing is permitted; a fresh lockout remains possible. Treat as unresolved, not proof of either full success or failed flash. Do not repeat dry printing to distinguish them.

Owner confirmed no power cycle yet. Screenshot: Status Monitor 3 reports printer busy, all four consumables marked with red X, manufacturer displayed as Epson original, ink type and production dates unknown, cartridge codes blank in detail dialog. This is evidence of incomplete/unknown cartridge metadata, not proof of a physical chip fault. Persistence still pending; wait for idle before normal shutdown.

## Power-cycle result

Owner reports normal shutdown/restart completed, green power LED steady and no other panel LEDs lit. Status Monitor screenshot now reads `Pronta` / `Está preparada para imprimir` and all four ink gauges visually full, no red X. With the owner-reported empty or very low black cartridge, this is a strong persistent behavioral validation of the intended ink-status/lockout bypass on this device, alongside the earlier actual cyan/yellow nozzle output. It does not establish full post-reboot CMYK printing, the exact flash contents, or updater success; retain the explicit 99% failure and 28% retry stall. Recommend no further printing or cleaning until all four channels have adequate physical ink.

Owner later reported that a document submitted hours earlier printed in black after the power cycle and subsequent maintenance-mode interaction. No image or print settings available; black appearance may come from residual black ink or composite color, so this is evidence of post-reboot print operation, not definitive proof of the black channel or full CMYK output. No ink refill or nonstandard ink use confirmed at this point.

After power cycle and a manual Web Config refresh, firmware still reported 20.26.MF22QA. The upstream XP-247 README documents a similar version-wait failure during firmware update; a common cause is plausible but not proven for XP-241.
