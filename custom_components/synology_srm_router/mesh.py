"""Mesh points of one SRM router, as the entities show them."""

from __future__ import annotations

from typing import TYPE_CHECKING

from aiosynologysrm import MeshNode

if TYPE_CHECKING:  # the coordinator imports this module
    from .coordinator import FastData


def mesh_points(data: FastData) -> dict[int, MeshNode]:
    """Return the mesh points by SRM's node id, without the device itself.

    The device itself is node 0: a standalone router or access point lists only itself, a mesh
    router lists its mesh points too.
    """
    if data.mesh is None:
        return {}
    return {n.node_id: n for n in data.mesh.nodes if n.node_id is not None and n.node_id > 0}


def mesh_point_label(node: MeshNode) -> str:
    """Return a mesh point's name as in SRM, else its node id."""
    return node.name or str(node.node_id)
