# Agent-tool-loop slice 1 (PLAN.md): ChainHead is the seed flow's only
# authored node. Mutation-capable. Emits a MutationBatch that adds
# axiom-official/mutation-demo's AddNode + the edge ChainHead→AddNode.
#
# The point of this node is to drive a *fork of a fork*: after the parent
# worker dispatches ChainHead and processes its MutationBatch, the child
# execution resumes at ChainHead's outgoing edges (ADR-051 resume-from-
# emitter) and dispatches AddNode. AddNode is ITSELF mutation_capable and
# emits its own MutationBatch (adding identity-demo's Identity), forking a
# second time. The resulting lineage is a 2-hop fork chain:
#   ChainHead → AddNode → Identity
# ChainHead never re-runs in the child — no idempotency tracking needed.
"""ChainHead — bootstrap node that forks to add mutation-demo's AddNode."""
from __future__ import annotations

from gen.axiom_official_mutation_demo_messages_messages_pb2 import Pulse
from gen.axiom_context import AxiomContext


# The single mutation_capable node in axiom-official/mutation-demo is
# AddNode. The v1 ADR-051 resolver picks it by the "one mutation_capable
# per package" invariant — we don't name it explicitly here. AddNode in
# turn adds identity-demo, producing the second fork.
ADDED_PACKAGE = "axiom-official/mutation-demo"
ADDED_PACKAGE_VERSION = "0.1.0"


def chain_head(ax: AxiomContext, input: Pulse) -> Pulse:
    try:
        new_iid = ax.mutation.flow.add_node(
            package=ADDED_PACKAGE,
            version=ADDED_PACKAGE_VERSION,
            node_name="AddNode",
        )
        pos = ax.reflection.flow.position
        ax.mutation.flow.add_edge(
            src_instance=pos.current_instance,
            dst_instance=new_iid,
        )
        ax.log.info(
            "ChainHead emitted MutationBatch",
            src_instance=pos.current_instance,
            new_iid=new_iid,
        )
    except Exception as exc:  # noqa: BLE001
        ax.log.error("ChainHead mutation buffer failed", error=str(exc))

    # Pass the Pulse through unchanged — resume-from-emitter carries this
    # output into the newly-added AddNode edge as its input.
    out = Pulse()
    out.text = input.text
    return out


__all__ = ["chain_head", "ADDED_PACKAGE", "ADDED_PACKAGE_VERSION"]
