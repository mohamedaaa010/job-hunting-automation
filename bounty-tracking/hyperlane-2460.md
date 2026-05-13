# Hyperlane #2460 — Bounty Tracking

**Status:** Comment posted, awaiting maintainer response. Thread now spam-polluted.
**Last update:** 2026-05-13

## Issue

- **URL:** https://github.com/hyperlane-xyz/hyperlane-monorepo/issues/2460
- **Title:** Relayers should offer to refund overpayments
- **Labels:** bounty, small (per maintainer; corrected scope is larger), area/relayer, area/IGP
- **Opened:** July 2023 by @nambrot
- **Assignee:** none
- **Competing PRs:** none

## Our Comment

- **URL:** https://github.com/hyperlane-xyz/hyperlane-monorepo/issues/2460#issuecomment-4424375097
- **Author:** mohamedaaa010
- **Posted:** 2026-05-11 19:47 UTC
- **Tone:** Substantive design engagement — 5 design questions + bounty status question
- **Reviewer signal expected:** @nambrot or another core maintainer engages on design questions (1-4), confirms bounty status (5)

**Note:** The initially-recorded ID `4417868680` was wrong — that's a spam comment from `idan57570-art`, not ours.

## Current Thread State (checked 2026-05-13)

1. `#4414334604` (2026-05-10, nambrot) — issue body content (note: original issue opened July 2023, this may be a re-render or recent edit metadata)
2. `#4417868680` (idan57570-art) — **spam**: "1 RTC claim. Wallet: BVf9eNCQFSamVQ2VwkQZ9UvkUX37j7Syk75DvZtutJef"
3. `#4424375097` (mohamedaaa010) — **our comment**
4. `#4427621913` (2026-05-12, idan57570-art) — **spam**: "Auditor Money Hunter. Wallet ready: RTC972526299366 @Scottcjn"
5. `#4434665133` (2026-05-12, don9x2E) — competing low-effort inquiry: "is bounty active and what's the payout"

**No maintainer reply yet.** Thread SNR is poor due to spam-bot pollution; this likely slows engagement.

**Action posture:** Wait. Do NOT re-ping. The substantive comment stands out on its own merits; pinging adds to thread noise.

## Corrected Scope (key finding)

Initial automated scoping incorrectly identified this as a 5-line ERC20 refund fix. Manual reading of `solidity/contracts/hooks/igp/InterchainGasPaymaster.sol` showed:

- The contract already refunds the `msg.value - quote` delta for native payments in `_payForGas` lines 461-474.
- The ERC20 path uses pull-semantics (`safeTransferFrom` exact amount) — there's no overpayment to refund there by design.
- The issue is asking for **post-delivery refund of unused gas budget** (Wormhole-style), not the pre-delivery overpayment refund that already exists.
- Realistic effort: 1-2+ weeks contingent on maintainer design input.

## Files Relevant to a Fix

Contract side:
- `solidity/contracts/hooks/igp/InterchainGasPaymaster.sol` — main IGP, `_payForGas` and `_postDispatch`
- `solidity/contracts/interfaces/IInterchainGasPaymaster.sol` — interface (may need new methods/events)
- `solidity/contracts/hooks/libs/StandardHookMetadata.sol` — possibly a new metadata bit for refund opt-in

Relayer side:
- `rust/main/agents/relayer/src/msg/gas_payment/mod.rs` — `GasPaymentEnforcer` trait, reads `InterchainGasPayment` events
- `rust/main/agents/relayer/src/msg/pending_message.rs` — main message processing loop (lines 51-89)
- `rust/main/chains/hyperlane-ethereum/src/contracts/interchain_gas.rs` — Ethereum IGP indexer

## Local Working Copy

- Path: `/home/user/work/hyperlane-monorepo/` (sparse-shallow clone)
- Sparse paths: `rust/main`, `solidity`, `typescript/sdk`
- AGENTS.md + CLAUDE.md confirmed AI-friendly (engineering rules at `/home/user/work/hyperlane-monorepo/AGENTS.md`)

## Next Actions (by branch)

### If maintainer replies with design direction (within 5 days):
1. Read their preferred answers to design questions 1-4.
2. Implement matching that direction in `/home/user/work/hyperlane-monorepo/`.
3. User forks `hyperlane-xyz/hyperlane-monorepo` on github.com.
4. Push branch to user's fork.
5. Open PR from fork — user submits via github.com UI or via local `gh` if installed.

### If maintainer says bounty is dead:
1. Pivot to a different hyperlane bounty target. Best candidates: medium-size design-heavy issues with no competing PRs (same playbook).

### If no reply in 5 days:
1. Pivot away from `hyperlane-xyz` entirely.
2. Try a different earning vector — Replit Bounties, Apify Actor Marketplace, or a security-bug-bounty program.

## Search Findings (Why This Target)

Verified during Phase 1-2 that the "$5–$20 boring win" target is structurally hard:
- Every checked hyperlane "small" bounty has competing open PRs (e.g. #4585 has 5+ PRs, #3401 has 2 active PRs).
- Anti-AI honeypots exist (Dasharo banana bread issue).
- Mid-aged "unclaimed" bounties are usually design-ambiguous, which is why nobody's grabbed them.
- #2460 stood out as the only "real + active + uncontested" target — at the cost of being design-heavy.
