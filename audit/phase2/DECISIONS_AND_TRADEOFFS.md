# Decisions, tradeoffs and approval gate

## Recommended decisions awaiting approval

1. **Visual direction:** Recommend Evidence Ledger. It supports the present question/source task and gives graph relationships a clear evidence role without making the unverified graph canvas the default screen. Knowledge Atlas and Operations Journal remain viable alternatives; see `DESIGN_DIRECTIONS.md` and interactive prototypes before approving.
2. **Navigation emphasis:** Put Ask and Documents before Graph. Keep Graph visible but mark unavailable until scoped data exists. Put Integrations and permissions in Settings only after their backend contracts are real.
3. **Trust language:** Replace “verified” and “connected” claims unless actual passage support and service readiness are measured. Show unavailable, partial and permission-denied states explicitly.
4. **Mobile model:** Use full-width tasks with closed navigation and evidence as a dedicated view. The 390 px sidebar defect is measured in Phase 1; shrinking its width alone is insufficient.
5. **Scope:** Phase 3 should implement approved shell, responsive patterns and truthful UI against current APIs where possible. Authentication, tenant-safe workspaces, durable ingestion, activity and agent execution remain dependent on later backend work. Prototypes are synthetic and make no live-service claims.

## Tradeoffs

| Choice | Gain | Cost / dependency |
|---|---|---|
| Evidence pane beside answer | Makes citations inspectable without context loss | Requires passage-level provenance from Phase 4; prototype must label synthetic evidence. |
| Graph as secondary specialized mode | Keeps distinctive technical story | Less immediate visual spectacle; real graph requires tenant/ACL controls and extraction. |
| Activity timeline | Supports audit and collaboration | Requires persistent event model; current mounted UI has no trustworthy activity feed. |
| Workspace switcher in shell | Clear enterprise mental model | Cannot imply isolation until authenticated tenant enforcement is complete. |
| Conservative motion | Fast repeated operations and reduced-motion safety | Fewer visible effects; craft must come from hierarchy, typography and interaction correctness. |

## Unresolved assumptions

Target organization size, identity provider, workspace membership model, document retention policy, expected mobile task frequency, supported file types, human review policy for AI claims and whether graph exploration is a daily or specialist task need product owner validation. No decision here asserts that the existing backend already supports these experiences.

## Approval gate

Approve a direction and the navigation/scope decisions after using the prototypes. Phase 3 begins only after explicit authorization. Approval of visual direction does not authorize release of unauthenticated or cross-tenant APIs; Phase 1 security gates still apply.
