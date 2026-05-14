#!/bin/bash
NEO4J_URI="${NEO4J_URI:-bolt://localhost:7687}"
NEO4J_USER="${NEO4J_USER:-neo4j}"
NEO4J_PASSWORD="${NEO4J_PASSWORD:-pwd1279!}"
NEO4J_DATABASE="${NEO4J_DATABASE:-neo4j}"

python scripts/collect_evidence.py                                           \
  --chapter-id price_developments                                            \
  --retrieval-mode "${MODE}"                                                 \
  --quarter "${QUARTER}"                                                     \
  --target-geography "${TARGET_GEOGRAPHY}"                                   \
  --manifest chapters/price_developments/config/source_manifest.json         \
  --retrieval-config chapters/price_developments/config/retrieval_config.json \
  --write-retrieval-profile "${MODE_DIR}/retrieval_profile.json"              \
  --output "${MODE_DIR}/current_evidence.json"                                \
  --neo4j-uri "${NEO4J_URI}"                                                  \
  --neo4j-user "${NEO4J_USER}"                                                \
  --neo4j-password "${NEO4J_PASSWORD}"                                        \
  --neo4j-database "${NEO4J_DATABASE}"
