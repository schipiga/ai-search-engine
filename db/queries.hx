QUERY UpsertTool(name: String, license: String, slot: String, is_soc2: Boolean, is_gdpr: Boolean, is_free: Boolean, stars: U32, maturity_score: F32, is_distributed: Boolean, cloud_native: Boolean, api_paradigm: String) =>
    existing <- N<Tool>::WHERE(_::{name}::EQ(name))
    tool <- existing::UpsertN({name: name, license: license, slot: slot, is_soc2: is_soc2, is_gdpr: is_gdpr, is_free: is_free, stars: stars, maturity_score: maturity_score, is_distributed: is_distributed, cloud_native: cloud_native, api_paradigm: api_paradigm})
    RETURN tool

QUERY GetAllTools() =>
    tools <- N<Tool>
    RETURN tools

QUERY FilterTools(slot: String, is_free: Boolean, is_gdpr: Boolean) =>
    results <- N<Tool>
               ::WHERE(AND(_::{slot}::EQ(slot), _::{is_free}::EQ(is_free), _::{is_gdpr}::EQ(is_gdpr)))

    RETURN results
