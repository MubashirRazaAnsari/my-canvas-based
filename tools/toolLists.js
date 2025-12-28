// Tool lists and categories for the AI Toolbox Hub

// Working Python tools (have backend implementation and work without LLM)
export const workingTools = [
  { name: "PDF to Word Converter", slug: "pdf_converter", description: "Convert PDF files to editable Word documents with preserved formatting.", category: "Document", icon: "📄" },
  { name: "Image Resizer", slug: "image_resizer", description: "Resize and compress images while maintaining quality.", category: "Image", icon: "🖼️" },
  { name: "JSON Formatter", slug: "json_formatter", description: "Beautify and validate JSON data with syntax highlighting.", category: "Utility", icon: "⚙️" },
  { name: "Text Summarizer", slug: "text_summarizer", description: "Generate concise summaries from long text using AI algorithms.", category: "AI", icon: "🧠" },
  { name: "CSV to Excel Converter", slug: "csv_to_excel", description: "Convert CSV files to Excel format with auto-formatting.", category: "Data", icon: "📊" },
  { name: "Keyword Extractor", slug: "keyword_extractor", description: "Extract important keywords from text using multiple methods.", category: "AI", icon: "🔍" },
  { name: "PDF Merger", slug: "pdf_merger", description: "Combine multiple PDF files into one document.", category: "Document", icon: "📄" },
  { name: "Grammar Corrector", slug: "grammar_corrector", description: "Check and correct grammar errors in text.", category: "AI", icon: "✏️" },
  { name: "Image Converter", slug: "image_converter", description: "Convert images between different formats.", category: "Image", icon: "🖼️" },
  { name: "Data Visualizer", slug: "data_visualizer", description: "Create charts and graphs from your data.", category: "Data", icon: "📊" },
  { name: "Text Case Converter", slug: "text_case_converter", description: "Convert text between different cases (UPPER, lower, Title, etc.).", category: "Utility", icon: "📝" },
  { name: "File Metadata Extractor", slug: "file_metadata_extractor", description: "Extract detailed metadata from various file types.", category: "Utility", icon: "📁" },
  { name: "Hash Generator", slug: "hash_generator", description: "Generate MD5, SHA1, SHA256, and other cryptographic hashes.", category: "Security", icon: "🔒" },
  { name: "JSON to CSV Converter", slug: "json_to_csv", description: "Convert JSON data to CSV format with customizable options.", category: "Data", icon: "📊" },
  { name: "CSV to JSON Converter", slug: "csv_to_json", description: "Convert CSV data to JSON format with multiple output options.", category: "Data", icon: "📊" },
  { name: "Duplicate Finder", slug: "duplicate_finder", description: "Find and remove duplicate rows in CSV files.", category: "Data", icon: "📊" },
  { name: "File Compressor", slug: "file_compressor", description: "Compress files into ZIP archives or extract ZIP files.", category: "Utility", icon: "📦" },
  { name: "PDF Compressor", slug: "pdf_compressor", description: "Compress PDF files to reduce file size.", category: "Document", icon: "📄" },
  { name: "Markdown Converter", slug: "markdown_converter", description: "Convert Markdown syntax to clean HTML with styling options.", category: "Utility", icon: "📝" },
  { name: "Regex Tester", slug: "regex_tester", description: "Test and debug regular expressions with real-time results.", category: "Utility", icon: "⚙️" },
  { name: "Base64 Converter", slug: "base64_converter", description: "Encode text to Base64 or decode Base64 to text.", category: "Utility", icon: "⚙️" },
  { name: "Random Data Generator", slug: "random_data_generator", description: "Generate fake names, emails, addresses, and JSON data.", category: "Utility", icon: "🎲" },
  { name: "QR Code Generator", slug: "qr_code_generator", description: "Generate QR codes from text or URLs.", category: "Utility", icon: "📱" },
  { name: "Color Palette Generator", slug: "color_palette_generator", description: "Extract dominant colors from images.", category: "Image", icon: "🎨" },
  { name: "Website Status Checker", slug: "website_status_checker", description: "Check if a website is up and get response details.", category: "Utility", icon: "🌐" },
  { name: "Password Generator", slug: "password_generator", description: "Generate secure, random passwords with customizable options.", category: "Security", icon: "🔒" },
  { name: "Email Extractor", slug: "email_extractor", description: "Extract email addresses from text or files.", category: "Utility", icon: "📧" },
  { name: "URL Extractor", slug: "url_extractor", description: "Extract URLs from text or files.", category: "Utility", icon: "🔗" },
  { name: "Phone Extractor", slug: "phone_extractor", description: "Extract phone numbers from text or files.", category: "Utility", icon: "📞" },
  { name: "Credit Card Extractor", slug: "credit_card_extractor", description: "Extract credit card numbers from text or files.", category: "Security", icon: "💳" },
  
  // New Tools from Toollist.md
  { name: "QR Code Reader", slug: "qr_code_reader", description: "Decode QR codes from uploaded images.", category: "Utility", icon: "📱" },
  { name: "File Type Detector", slug: "file_type_detector", description: "Detect MIME type and extension of uploaded files.", category: "Utility", icon: "🔍" },
  { name: "Image to PDF", slug: "image_to_pdf", description: "Convert multiple images into a single PDF.", category: "Document", icon: "📄" },
  { name: "PDF Page Extractor", slug: "pdf_page_extractor", description: "Extract or split specific pages from PDFs.", category: "Document", icon: "📄" },
  { name: "Text to PDF", slug: "text_to_pdf", description: "Convert plain text to styled PDF.", category: "Document", icon: "📄" },
  { name: "Watermark Adder", slug: "watermark_adder", description: "Add logos or text watermarks to images.", category: "Image", icon: "🖼️" },
  
  // Email Tools Fleet
  { name: "Email Verifier", slug: "email_verifier", description: "Validate email addresses with syntax, MX, DNS, and disposable domain checks.", category: "Email", icon: "📧" },
  { name: "Bulk Email Verifier", slug: "bulk_email_verifier", description: "Verify large lists of email addresses with CSV upload and background processing.", category: "Email", icon: "📋" },
  { name: "HTML Email Template Builder", slug: "email_template_builder", description: "Create responsive HTML email templates with drag-and-drop editor.", category: "Email", icon: "🎨" },
  { name: "Email Preview Tool", slug: "email_preview", description: "Preview HTML emails across different clients and devices.", category: "Email", icon: "👁️" },
  { name: "Email Header Analyzer", slug: "email_header_analyzer", description: "Analyze email headers for SPF, DKIM, DMARC, and spam score.", category: "Email", icon: "🔍" },
  { name: "Email Formatter", slug: "email_formatter", description: "Clean, normalize, and deduplicate email lists.", category: "Email", icon: "🧹" },
  
  // Audio Tools Suite
  { name: "Audio Converter", slug: "audio_converter", description: "Convert between MP3, WAV, FLAC, AAC, and OGG formats.", category: "Audio", icon: "🎵" },
  { name: "Audio Compressor", slug: "audio_compressor", description: "Compress audio files to reduce size while maintaining quality.", category: "Audio", icon: "🗜️" },
  { name: "Audio Analyzer", slug: "audio_analyzer", description: "Analyze audio files and extract detailed technical information.", category: "Audio", icon: "📊" },
  { name: "Audio Noise Reducer", slug: "audio_noise_reducer", description: "Remove background noise from audio recordings.", category: "Audio", icon: "🔇" },
  { name: "Audio Merger", slug: "audio_merger", description: "Combine multiple audio files into one with various merge modes.", category: "Audio", icon: "🔗" },
  
  // Video Tools Suite
  { name: "Video Converter", slug: "video_converter", description: "Convert between MP4, AVI, MOV, MKV, and WebM formats.", category: "Video", icon: "🎬" },
  { name: "Video Compressor", slug: "video_compressor", description: "Compress video files to reduce size with quality control.", category: "Video", icon: "🗜️" },
  { name: "Video Trimmer", slug: "video_trimmer", description: "Trim video files to specific time ranges or durations.", category: "Video", icon: "✂️" },
  { name: "Video Thumbnail Generator", slug: "video_thumbnail_generator", description: "Extract thumbnails from video files at specified intervals.", category: "Video", icon: "🖼️" },
  { name: "Video Merger", slug: "video_merger", description: "Combine multiple video files with transitions and effects.", category: "Video", icon: "🔗" },
  
  // Social Media Tools Suite
  { name: "Social Link Analyzer", slug: "social_link_analyzer", description: "Analyze social media links and extract metadata.", category: "Social", icon: "🔗" },
  { name: "Hashtag Generator", slug: "hashtag_generator", description: "Generate relevant hashtags for social media posts.", category: "Social", icon: "#️⃣" },
  
  // SEO Tools Suite
  { name: "SEO Analyzer", slug: "seo_analyzer", description: "Analyze website SEO metrics and provide recommendations.", category: "SEO", icon: "🔍" },
  { name: "Meta Tag Generator", slug: "meta_tag_generator", description: "Generate SEO meta tags for websites.", category: "SEO", icon: "🏷️" },
  
  // Developer Tools Suite
  { name: "JWT Generator", slug: "jwt_generator", description: "Generate and decode JWT tokens with various algorithms.", category: "Developer", icon: "🔐" },
  { name: "API Request Builder", slug: "api_request_builder", description: "Build and test API requests with code examples.", category: "Developer", icon: "🔧" },
  
  // Finance Tools Suite
  { name: "Currency Converter", slug: "currency_converter", description: "Convert between different currencies with live rates.", category: "Finance", icon: "💱" },
  { name: "Loan Calculator", slug: "loan_calculator", description: "Calculate EMI, interest, and payoff schedule.", category: "Finance", icon: "🏦" },
  { name: "Compound Interest Calculator", slug: "compound_interest_calculator", description: "Calculate investment growth over time.", category: "Finance", icon: "📈" },
  { name: "Tax Calculator", slug: "tax_calculator", description: "Estimate tax based on income bracket.", category: "Finance", icon: "🧾" },
  { name: "Budget Planner", slug: "budget_planner", description: "Create and analyze personal budgets.", category: "Finance", icon: "💰" },
  
  // Design Tools Suite
  { name: "Advanced Color Palette Generator", slug: "color_palette_generator_advanced", description: "Generate harmonious color palettes with advanced options.", category: "Design", icon: "🎨" },
  { name: "Gradient Generator", slug: "gradient_generator", description: "Create CSS gradients with preview and variations.", category: "Design", icon: "🌈" },
  
  // Text Processing Suite
  { name: "Advanced Text Case Converter", slug: "text_case_converter_advanced", description: "Convert text between different cases with advanced options.", category: "Text", icon: "📝" },
  { name: "Lorem Ipsum Generator", slug: "lorem_ipsum_generator", description: "Generate placeholder text for design and development.", category: "Text", icon: "📄" },
  
  // Productivity Tools Suite
  { name: "Task Manager", slug: "task_manager", description: "Create and manage tasks with priorities and deadlines.", category: "Productivity", icon: "✅" },
  { name: "Time Tracker", slug: "time_tracker", description: "Track time spent on different activities and projects.", category: "Productivity", icon: "⏱️" },
  { name: "Pomodoro Timer", slug: "pomodoro_timer", description: "Focus timer for productivity using the Pomodoro Technique.", category: "Productivity", icon: "🍅" },
  { name: "Habit Tracker", slug: "habit_tracker", description: "Track daily habits and build consistency over time.", category: "Productivity", icon: "📈" },
  { name: "Goal Tracker", slug: "goal_tracker", description: "Set and track progress towards personal and professional goals.", category: "Productivity", icon: "🎯" },
  
  // Security Tools Suite
  { name: "Password Strength Checker", slug: "password_strength_checker", description: "Analyze password security and get improvement suggestions.", category: "Security", icon: "🔒" },
  { name: "Secure File Encryptor", slug: "secure_file_encryptor", description: "Encrypt and decrypt files with AES encryption.", category: "Security", icon: "🔐" },
  { name: "SSL Certificate Checker", slug: "ssl_certificate_checker", description: "Analyze SSL certificates and check expiry dates.", category: "Security", icon: "🛡️" },
  { name: "Network Security Scanner", slug: "network_security_scanner", description: "Scan networks for security vulnerabilities and open ports.", category: "Security", icon: "🔍" },
  { name: "Data Breach Checker", slug: "data_breach_checker", description: "Check if your data has been compromised in known breaches.", category: "Security", icon: "🚨" },
  
  // Network Tools Suite
  { name: "Ping Tester", slug: "ping_tester", description: "Test network connectivity and measure latency to hosts.", category: "Network", icon: "📡" },
  { name: "Port Scanner", slug: "port_scanner", description: "Scan for open ports on target hosts and services.", category: "Network", icon: "🔍" },
  { name: "DNS Lookup", slug: "dns_lookup", description: "Resolve domain names and query DNS records.", category: "Network", icon: "🌐" },
  { name: "Traceroute", slug: "traceroute", description: "Trace network path and identify routing hops.", category: "Network", icon: "🛤️" },
  { name: "Bandwidth Tester", slug: "bandwidth_tester", description: "Test network bandwidth and internet speed.", category: "Network", icon: "⚡" },
  
  // Web Development Tools Suite
  { name: "CSS Minifier", slug: "css_minifier", description: "Minify CSS code for production deployment.", category: "WebDev", icon: "🎨" },
  { name: "JavaScript Minifier", slug: "javascript_minifier", description: "Minify JavaScript code for production deployment.", category: "WebDev", icon: "⚡" },
  { name: "HTML Validator", slug: "html_validator", description: "Validate HTML markup and check for errors.", category: "WebDev", icon: "✅" },
  { name: "Base64 Encoder/Decoder", slug: "base64_encoder", description: "Encode and decode Base64 strings.", category: "WebDev", icon: "🔤" },
  { name: "URL Shortener", slug: "url_shortener", description: "Create short URLs and manage redirects.", category: "WebDev", icon: "🔗" },
  
  // Data Analysis Tools Suite
  { name: "Statistical Analyzer", slug: "statistical_analyzer", description: "Analyze data and generate statistical insights.", category: "DataAnalysis", icon: "📊" },
  { name: "Data Cleaner", slug: "data_cleaner", description: "Clean and preprocess datasets for analysis.", category: "DataAnalysis", icon: "🧹" },
  { name: "Chart Generator", slug: "chart_generator", description: "Generate various types of charts and visualizations.", category: "DataAnalysis", icon: "📈" },
  { name: "Data Exporter", slug: "data_exporter", description: "Export data in various formats (CSV, JSON, Excel).", category: "DataAnalysis", icon: "📤" },
  { name: "Data Merger", slug: "data_merger", description: "Merge multiple datasets efficiently.", category: "DataAnalysis", icon: "🔗" },
  
  // Content Creation Tools Suite
  { name: "Blog Post Generator", slug: "blog_post_generator", description: "Generate professional blog post content.", category: "Content", icon: "📝" },
  { name: "Social Media Generator", slug: "social_media_generator", description: "Generate posts for different social platforms.", category: "Content", icon: "📱" },
  { name: "Email Template Generator", slug: "email_template_generator", description: "Generate professional email templates.", category: "Content", icon: "✉️" },
  { name: "Content Planner", slug: "content_planner", description: "Plan and organize content strategy.", category: "Content", icon: "📅" },
];

// AI tools that need "Coming Soon" overlay (require LLM or complex AI processing)
export const aiTools = [
  { name: "AI Text Generator", slug: "text_generator", description: "Generate high-quality content powered by advanced LLMs.", category: "AI", icon: "💡", badge: "New", comingSoon: true },
  { name: "Image Intelligence", slug: "image_ai", description: "Perform vision tasks with cutting-edge neural networks.", category: "AI", icon: "🧠", comingSoon: true },
  { name: "NLP Toolkit", slug: "nlp_toolkit", description: "Text analysis and language understanding with NLP.", category: "AI", icon: "🧠", comingSoon: true },
];

// Coming soon tools (no backend implementation yet)
export const comingSoonTools = [
  { name: "Python Script Runner", slug: "python_runner", description: "Execute Python code instantly with real-time output.", category: "Python", icon: "🐍", badge: "Popular", comingSoon: true },
  { name: "Code Optimizer", slug: "code_optimizer", description: "Analyze and improve Python code performance automatically.", category: "Python", icon: "⚡", badge: "Popular", comingSoon: true },
  { name: "ML Pipeline Builder", slug: "ml_pipeline", description: "Build and deploy machine learning pipelines easily.", category: "Python", icon: "🔧", comingSoon: true },
  { name: "Data Analyzer Pro", slug: "data_analyzer", description: "Analyze and visualize datasets with AI-driven insights.", category: "Data", icon: "📊", comingSoon: true },
  { name: "API Integration Hub", slug: "api_hub", description: "Connect and manage multiple AI and Python APIs.", category: "Integration", icon: "🔗", badge: "New", comingSoon: true },
];

// Combine all tools
export const allTools = [...workingTools, ...aiTools, ...comingSoonTools];

// Categories for filtering
export const categories = ['All', 'AI', 'Python', 'Data', 'Document', 'Image', 'Email', 'Audio', 'Video', 'Social', 'SEO', 'Developer', 'Finance', 'Design', 'Text', 'Productivity', 'Security', 'Network', 'WebDev', 'DataAnalysis', 'Content', 'Utility', 'Integration'];

// Tool statistics
export const toolStats = {
  total: allTools.length,
  working: workingTools.length,
  ai: aiTools.length,
  comingSoon: comingSoonTools.length,
  categories: categories.length - 1 // Exclude 'All'
};