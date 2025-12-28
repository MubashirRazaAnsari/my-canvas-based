"""
Tool Registry - Maps tool names to their category and module paths
"""

# Tool mapping: tool_name -> (category, module_path)
TOOL_REGISTRY = {
    # Document Tools
    'pdf_converter': ('document', 'tools.document.pdf_converter'),
    'pdf_merger': ('document', 'tools.document.pdf_merger'),
    'pdf_compressor': ('document', 'tools.document.pdf_compressor'),
    'pdf_page_extractor': ('document', 'tools.document.pdf_page_extractor'),
    'text_to_pdf': ('document', 'tools.document.text_to_pdf'),
    'image_to_pdf': ('document', 'tools.document.image_to_pdf'),
    'text_case_converter': ('document', 'tools.document.text_case_converter'),
    'text_case_converter_advanced': ('document', 'tools.document.text_case_converter_advanced'),
    'text_summarizer': ('document', 'tools.document.text_summarizer'),
    
    # Image Tools
    'image_resizer': ('image', 'tools.image.image_resizer'),
    'image_converter': ('image', 'tools.image.image_converter'),
    'color_palette_generator': ('image', 'tools.image.color_palette_generator'),
    'color_palette_generator_advanced': ('image', 'tools.image.color_palette_generator_advanced'),
    'watermark_adder': ('image', 'tools.image.watermark_adder'),
    
    # Audio Tools
    'audio_converter': ('audio', 'tools.audio.audio_converter'),
    'audio_analyzer': ('audio', 'tools.audio.audio_analyzer'),
    'audio_compressor': ('audio', 'tools.audio.audio_compressor'),
    'audio_noise_reducer': ('audio', 'tools.audio.audio_noise_reducer'),
    'audio_merger': ('audio', 'tools.audio.audio_merger'),
    
    # Video Tools
    'video_converter': ('video', 'tools.video.video_converter'),
    'video_compressor': ('video', 'tools.video.video_compressor'),
    'video_trimmer': ('video', 'tools.video.video_trimmer'),
    'video_thumbnail_generator': ('video', 'tools.video.video_thumbnail_generator'),
    'video_merger': ('video', 'tools.video.video_merger'),
    
    # Network Tools
    'ping_tester': ('network', 'tools.network.ping_tester'),
    'port_scanner': ('network', 'tools.network.port_scanner'),
    'dns_lookup': ('network', 'tools.network.dns_lookup'),
    'traceroute': ('network', 'tools.network.traceroute'),
    'bandwidth_tester': ('network', 'tools.network.bandwidth_tester'),
    'network_security_scanner': ('network', 'tools.network.network_security_scanner'),
    'ssl_certificate_checker': ('network', 'tools.network.ssl_certificate_checker'),
    'website_status_checker': ('network', 'tools.network.website_status_checker'),
    
    # Security Tools
    'password_generator': ('security', 'tools.security.password_generator'),
    'password_strength_checker': ('security', 'tools.security.password_strength_checker'),
    'hash_generator': ('security', 'tools.security.hash_generator'),
    'secure_file_encryptor': ('security', 'tools.security.secure_file_encryptor'),
    'data_breach_checker': ('security', 'tools.security.data_breach_checker'),
    'jwt_generator': ('security', 'tools.security.jwt_generator'),
    
    # Data Tools
    'csv_to_excel': ('data', 'tools.data.csv_to_excel'),
    'csv_to_json': ('data', 'tools.data.csv_to_json'),
    'json_to_csv': ('data', 'tools.data.json_to_csv'),
    'json_formatter': ('data', 'tools.data.json_formatter'),
    'data_visualizer': ('data', 'tools.data.data_visualizer'),
    'statistical_analyzer': ('data', 'tools.data.statistical_analyzer'),
    'data_cleaner': ('data', 'tools.data.data_cleaner'),
    'data_merger': ('data', 'tools.data.data_merger'),
    'data_exporter': ('data', 'tools.data.data_exporter'),
    'chart_generator': ('data', 'tools.data.chart_generator'),
    'duplicate_finder': ('data', 'tools.data.duplicate_finder'),
    
    # Email Tools
    'email_verifier': ('email', 'tools.email.email_verifier'),
    'bulk_email_verifier': ('email', 'tools.email.bulk_email_verifier'),
    'email_header_analyzer': ('email', 'tools.email.email_header_analyzer'),
    'email_preview': ('email', 'tools.email.email_preview'),
    'email_template_builder': ('email', 'tools.email.email_template_builder'),
    'email_template_generator': ('email', 'tools.email.email_template_generator'),
    'email_formatter': ('email', 'tools.email.email_formatter'),
    'email_extractor': ('email', 'tools.email.email_extractor'),
    
    # Web Tools
    'seo_analyzer': ('web', 'tools.web.seo_analyzer'),
    'meta_tag_generator': ('web', 'tools.web.meta_tag_generator'),
    'html_validator': ('web', 'tools.web.html_validator'),
    'css_minifier': ('web', 'tools.web.css_minifier'),
    'javascript_minifier': ('web', 'tools.web.javascript_minifier'),
    'url_shortener': ('web', 'tools.web.url_shortener'),
    'base64_encoder': ('web', 'tools.web.base64_encoder'),
    'base64_converter': ('web', 'tools.web.base64_converter'),
    'api_request_builder': ('web', 'tools.web.api_request_builder'),
    'url_extractor': ('web', 'tools.web.url_extractor'),
    
    # Finance Tools
    'currency_converter': ('finance', 'tools.finance.currency_converter'),
    'loan_calculator': ('finance', 'tools.finance.loan_calculator'),
    'compound_interest_calculator': ('finance', 'tools.finance.compound_interest_calculator'),
    'tax_calculator': ('finance', 'tools.finance.tax_calculator'),
    'budget_planner': ('finance', 'tools.finance.budget_planner'),
    'credit_card_extractor': ('finance', 'tools.finance.credit_card_extractor'),
    
    # Productivity Tools
    'task_manager': ('productivity', 'tools.productivity.task_manager'),
    'time_tracker': ('productivity', 'tools.productivity.time_tracker'),
    'pomodoro_timer': ('productivity', 'tools.productivity.pomodoro_timer'),
    'habit_tracker': ('productivity', 'tools.productivity.habit_tracker'),
    'goal_tracker': ('productivity', 'tools.productivity.goal_tracker'),
    
    # Developer Tools
    'regex_tester': ('developer', 'tools.developer.regex_tester'),
    'file_compressor': ('developer', 'tools.developer.file_compressor'),
    'file_metadata_extractor': ('developer', 'tools.developer.file_metadata_extractor'),
    'file_type_detector': ('developer', 'tools.developer.file_type_detector'),
    'qr_code_generator': ('developer', 'tools.developer.qr_code_generator'),
    'qr_code_reader': ('developer', 'tools.developer.qr_code_reader'),
    
    # Social Tools
    'hashtag_generator': ('social', 'tools.social.hashtag_generator'),
    'social_link_analyzer': ('social', 'tools.social.social_link_analyzer'),
    'social_media_generator': ('social', 'tools.social.social_media_generator'),
    
    # Content Tools
    'blog_post_generator': ('content', 'tools.content.blog_post_generator'),
    'content_planner': ('content', 'tools.content.content_planner'),
    'gradient_generator': ('content', 'tools.content.gradient_generator'),
    'lorem_ipsum_generator': ('content', 'tools.content.lorem_ipsum_generator'),
    
    # Utility Tools
    'random_data_generator': ('utility', 'tools.utility.random_data_generator'),
    'markdown_converter': ('utility', 'tools.utility.markdown_converter'),
    'grammar_corrector': ('utility', 'tools.utility.grammar_corrector'),
    'keyword_extractor': ('utility', 'tools.utility.keyword_extractor'),
    'phone_extractor': ('utility', 'tools.utility.phone_extractor'),
}

def get_tool_module_path(tool_name):
    """Get the module path for a tool"""
    if tool_name in TOOL_REGISTRY:
        return TOOL_REGISTRY[tool_name][1]
    return None

def get_tool_category(tool_name):
    """Get the category for a tool"""
    if tool_name in TOOL_REGISTRY:
        return TOOL_REGISTRY[tool_name][0]
    return None

def get_all_tools():
    """Get all tools organized by category"""
    tools_by_category = {}
    for tool_name, (category, _) in TOOL_REGISTRY.items():
        if category not in tools_by_category:
            tools_by_category[category] = []
        tools_by_category[category].append(tool_name)
    return tools_by_category

def get_tool_list():
    """Get a flat list of all tool names"""
    return list(TOOL_REGISTRY.keys())
