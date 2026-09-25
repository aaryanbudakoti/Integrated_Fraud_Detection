"""
Builds the account-relationship graph in NetworkX from transaction data.

Graph construction: one edge per PaySim transaction, linking the origin
account (nameOrig) to the destination account (nameDest). PaySim has no
device/IP fields, so this transaction-linkage graph is the actual data
source for every downstream relational feature — not an approximation
of a device/IP graph.

STATUS: not yet implemented — scaffold placeholder from Phase 1 (repo setup).
Implemented in: Phase 8.
"""
