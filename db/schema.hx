N::Tool {
    name: String,
    license: String,
    slot: String,
    is_soc2: Boolean,
    is_gdpr: Boolean,
    is_free: Boolean,
    stars: U32,
    maturity_score: F32,
    is_distributed: Boolean,
    cloud_native: Boolean,
    api_paradigm: String,
}

V::Info {
    content: String,
}

E::AdvertTool {
    src: Tool,
    dst: Tool,
}

E::AttendantTool {
    src: Tool,
    dst: Tool,
}

E::ToolInfo {
    src: Tool,
    dst: Info,
}
