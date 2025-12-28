// Tool configurations for all tools
export const toolConfigs = {
  // Working Python tools (have backend implementation)
  pdf_converter: {
    name: "PDF to Word Converter",
    description: "Convert PDF files to editable Word documents with preserved formatting",
    icon: "📄",
    color: "bg-red-500",
    inputs: [
      { type: "file", name: "file", label: "Upload PDF File", accept: ".pdf", required: true }
    ]
  },
  image_resizer: {
    name: "Image Resizer",
    description: "Resize and compress images while maintaining quality",
    icon: "🖼️",
    color: "bg-blue-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*", required: true },
      { type: "number", name: "width", label: "Width (px)", placeholder: "800", required: true },
      { type: "number", name: "height", label: "Height (px)", placeholder: "600", required: true },
      { type: "number", name: "quality", label: "Quality (1-100)", placeholder: "85", min: 1, max: 100 },
      { type: "checkbox", name: "maintain_aspect", label: "Maintain Aspect Ratio", defaultChecked: true }
    ]
  },
  json_formatter: {
    name: "JSON Formatter",
    description: "Beautify and validate JSON data with syntax highlighting",
    icon: "📊",
    color: "bg-green-500",
    inputs: [
      { type: "file", name: "file", label: "Upload JSON File", accept: ".json" },
      { type: "textarea", name: "json_text", label: "Or paste JSON text", placeholder: '{"key": "value"}' },
      { type: "number", name: "indent", label: "Indentation", placeholder: "2", min: 0, max: 8 },
      { type: "checkbox", name: "sort_keys", label: "Sort Keys Alphabetically" }
    ]
  },
  text_summarizer: {
    name: "Text Summarizer",
    description: "Generate concise summaries from long text using AI algorithms",
    icon: "🤖",
    color: "bg-purple-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Text File", accept: ".txt,.md" },
      { type: "textarea", name: "text_data", label: "Or paste text", placeholder: "Enter your text here..." },
      { type: "number", name: "summary_length", label: "Summary Length (sentences)", placeholder: "3", min: 1, max: 20 },
      { type: "select", name: "algorithm", label: "Algorithm", options: [
        { value: "textrank", label: "TextRank" },
        { value: "lsa", label: "LSA" },
        { value: "luhn", label: "Luhn" }
      ]}
    ]
  },
  csv_to_excel: {
    name: "CSV to Excel Converter",
    description: "Convert CSV files to Excel format with auto-formatting",
    icon: "📈",
    color: "bg-yellow-500",
    inputs: [
      { type: "file", name: "file", label: "Upload CSV File", accept: ".csv", required: true },
      { type: "text", name: "delimiter", label: "Delimiter", placeholder: ",", defaultValue: "," },
      { type: "text", name: "encoding", label: "Encoding", placeholder: "utf-8", defaultValue: "utf-8" },
      { type: "text", name: "sheet_name", label: "Sheet Name", placeholder: "Sheet1", defaultValue: "Sheet1" }
    ]
  },
  keyword_extractor: {
    name: "Keyword Extractor",
    description: "Extract important keywords from text using multiple methods",
    icon: "🔍",
    color: "bg-indigo-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Text File", accept: ".txt,.md" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter your text here..." },
      { type: "number", name: "num_keywords", label: "Number of Keywords", placeholder: "10", min: 1, max: 50 },
      { type: "select", name: "method", label: "Extraction Method", options: [
        { value: "frequency", label: "Frequency-based" },
        { value: "tfidf", label: "TF-IDF" }
      ]},
      { type: "checkbox", name: "remove_stopwords", label: "Remove Stopwords", defaultChecked: true },
      { type: "number", name: "min_word_length", label: "Minimum Word Length", placeholder: "3", min: 1, max: 10 }
    ]
  },
  pdf_merger: {
    name: "PDF Merger",
    description: "Combine multiple PDF files into one document",
    icon: "📚",
    color: "bg-orange-500",
    inputs: [
      { type: "file", name: "file", label: "Upload PDF Files", accept: ".pdf", required: true, multiple: true },
      { type: "file", name: "file2", label: "Additional PDF File", accept: ".pdf", hidden: true },
      { type: "file", name: "file3", label: "Additional PDF File", accept: ".pdf", hidden: true },
      { type: "file", name: "file4", label: "Additional PDF File", accept: ".pdf", hidden: true },
      { type: "file", name: "file5", label: "Additional PDF File", accept: ".pdf", hidden: true }
    ]
  },
  grammar_corrector: {
    name: "Grammar Corrector",
    description: "Check and correct grammar errors in text",
    icon: "✏️",
    color: "bg-teal-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Text File", accept: ".txt,.md" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter your text here..." },
      { type: "checkbox", name: "auto_correct", label: "Auto-correct Errors" },
      { type: "select", name: "language", label: "Language", options: [
        { value: "en-US", label: "English (US)" },
        { value: "en-GB", label: "English (UK)" },
        { value: "es", label: "Spanish" },
        { value: "fr", label: "French" },
        { value: "de", label: "German" }
      ]}
    ]
  },
  image_converter: {
    name: "Image Converter",
    description: "Convert images between different formats",
    icon: "🔄",
    color: "bg-pink-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*", required: true },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "JPEG", label: "JPEG" },
        { value: "PNG", label: "PNG" },
        { value: "WEBP", label: "WEBP" },
        { value: "BMP", label: "BMP" },
        { value: "TIFF", label: "TIFF" }
      ], required: true },
      { type: "number", name: "quality", label: "Quality (1-100)", placeholder: "90", min: 1, max: 100 }
    ]
  },
  data_visualizer: {
    name: "Data Visualizer",
    description: "Create charts and graphs from your data",
    icon: "📊",
    color: "bg-emerald-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Data File", accept: ".csv,.xlsx" },
      { type: "textarea", name: "json_data", label: "Or paste JSON data", placeholder: '[{"x": 1, "y": 2}]' },
      { type: "select", name: "chart_type", label: "Chart Type", options: [
        { value: "line", label: "Line Chart" },
        { value: "bar", label: "Bar Chart" },
        { value: "scatter", label: "Scatter Plot" },
        { value: "pie", label: "Pie Chart" },
        { value: "histogram", label: "Histogram" }
      ]},
      { type: "text", name: "x_column", label: "X-axis Column", placeholder: "Column name" },
      { type: "text", name: "y_column", label: "Y-axis Column", placeholder: "Column name" },
      { type: "text", name: "title", label: "Chart Title", placeholder: "My Chart" }
    ]
  },
  text_case_converter: {
    name: "Text Case Converter",
    description: "Convert text between different cases (UPPER, lower, Title, etc.)",
    icon: "🔤",
    color: "bg-emerald-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Text File", accept: ".txt,.md" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter your text here..." },
      { type: "select", name: "case_type", label: "Case Type", options: [
        { value: "uppercase", label: "UPPERCASE" },
        { value: "lowercase", label: "lowercase" },
        { value: "title", label: "Title Case" },
        { value: "sentence", label: "Sentence case" },
        { value: "camel", label: "camelCase" },
        { value: "pascal", label: "PascalCase" },
        { value: "snake", label: "snake_case" },
        { value: "kebab", label: "kebab-case" },
        { value: "alternating", label: "AlTeRnAtInG cAsE" }
      ]}
    ]
  },
  file_metadata_extractor: {
    name: "File Metadata Extractor",
    description: "Extract detailed metadata from various file types",
    icon: "📋",
    color: "bg-gray-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: "*", required: true }
    ]
  },
  hash_generator: {
    name: "Hash Generator",
    description: "Generate MD5, SHA1, SHA256, and other cryptographic hashes",
    icon: "🔐",
    color: "bg-purple-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File" },
      { type: "textarea", name: "text_data", label: "Or enter text", placeholder: "Enter text to hash..." },
      { type: "checkbox", name: "hash_types", label: "Hash Types", options: [
        { value: "md5", label: "MD5" },
        { value: "sha1", label: "SHA1" },
        { value: "sha256", label: "SHA256" },
        { value: "sha512", label: "SHA512" },
        { value: "blake2b", label: "BLAKE2b" },
        { value: "blake2s", label: "BLAKE2s" }
      ], defaultValue: ["md5", "sha1", "sha256"] },
      { type: "checkbox", name: "include_salt", label: "Include Salt" },
      { type: "text", name: "salt", label: "Salt Value", placeholder: "Optional salt" }
    ]
  },
  json_to_csv: {
    name: "JSON to CSV Converter",
    description: "Convert JSON data to CSV format with customizable options",
    icon: "📊",
    color: "bg-green-500",
    inputs: [
      { type: "file", name: "file", label: "Upload JSON File", accept: ".json" },
      { type: "textarea", name: "json_text", label: "Or paste JSON text", placeholder: '{"key": "value"}' },
      { type: "text", name: "delimiter", label: "Delimiter", placeholder: ",", defaultValue: "," },
      { type: "text", name: "encoding", label: "Encoding", placeholder: "utf-8", defaultValue: "utf-8" },
      { type: "checkbox", name: "flatten_nested", label: "Flatten Nested Objects" }
    ]
  },
  csv_to_json: {
    name: "CSV to JSON Converter",
    description: "Convert CSV data to JSON format with multiple output options",
    icon: "📈",
    color: "bg-blue-500",
    inputs: [
      { type: "file", name: "file", label: "Upload CSV File", accept: ".csv", required: true },
      { type: "text", name: "delimiter", label: "Delimiter", placeholder: ",", defaultValue: "," },
      { type: "text", name: "encoding", label: "Encoding", placeholder: "utf-8", defaultValue: "utf-8" },
      { type: "select", name: "json_format", label: "JSON Format", options: [
        { value: "records", label: "Records (Array of Objects)" },
        { value: "values", label: "Values (Array of Arrays)" },
        { value: "index", label: "Index (Object with Index Keys)" },
        { value: "table", label: "Table (Schema + Data)" }
      ]}
    ]
  },
  duplicate_finder: {
    name: "Duplicate Finder",
    description: "Find and remove duplicate rows in CSV files",
    icon: "🔍",
    color: "bg-orange-500",
    inputs: [
      { type: "file", name: "file", label: "Upload CSV File", accept: ".csv", required: true },
      { type: "text", name: "delimiter", label: "Delimiter", placeholder: ",", defaultValue: "," },
      { type: "text", name: "encoding", label: "Encoding", placeholder: "utf-8", defaultValue: "utf-8" },
      { type: "text", name: "subset_columns", label: "Columns to Check", placeholder: "col1,col2 (leave empty for all columns)" },
      { type: "select", name: "keep_duplicates", label: "Keep Duplicates", options: [
        { value: "first", label: "Keep First Occurrence" },
        { value: "last", label: "Keep Last Occurrence" },
        { value: "false", label: "Remove All Duplicates" }
      ]},
      { type: "checkbox", name: "show_duplicates_only", label: "Show Only Duplicates" }
    ]
  },
  file_compressor: {
    name: "File Compressor",
    description: "Compress files into ZIP archives or extract ZIP files",
    icon: "📦",
    color: "bg-indigo-500",
    inputs: [
      { type: "select", name: "action", label: "Action", options: [
        { value: "compress", label: "Compress Files" },
        { value: "extract", label: "Extract ZIP" }
      ], required: true },
      { type: "file", name: "files", label: "Upload Files (for compression)", accept: "*", multiple: true },
      { type: "file", name: "file", label: "Upload ZIP File (for extraction)", accept: ".zip" },
      { type: "text", name: "archive_name", label: "Archive Name", placeholder: "archive", defaultValue: "archive" },
      { type: "number", name: "compression_level", label: "Compression Level", placeholder: "6", min: 0, max: 9, defaultValue: 6 }
    ]
  },
  pdf_compressor: {
    name: "PDF Compressor",
    description: "Compress PDF files to reduce file size",
    icon: "📄",
    color: "bg-red-500",
    inputs: [
      { type: "file", name: "file", label: "Upload PDF File", accept: ".pdf", required: true },
      { type: "select", name: "compression_level", label: "Compression Level", options: [
        { value: "low", label: "Low (Fast)" },
        { value: "medium", label: "Medium (Balanced)" },
        { value: "high", label: "High (Maximum)" }
      ]},
      { type: "checkbox", name: "remove_images", label: "Remove Images" },
      { type: "checkbox", name: "remove_metadata", label: "Remove Metadata" }
    ]
  },
  markdown_converter: {
    name: "Markdown to HTML Converter",
    description: "Convert Markdown syntax to clean HTML with styling options",
    icon: "📝",
    color: "bg-teal-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Markdown File", accept: ".md,.markdown" },
      { type: "textarea", name: "markdown_text", label: "Or paste Markdown text", placeholder: "# Heading\n\n**Bold text**" },
      { type: "checkbox", name: "extensions", label: "Extensions", options: [
        { value: "extra", label: "Extra" },
        { value: "codehilite", label: "Code Highlighting" },
        { value: "toc", label: "Table of Contents" },
        { value: "tables", label: "Tables" },
        { value: "fenced_code", label: "Fenced Code Blocks" }
      ], defaultValue: ["extra", "codehilite", "toc"] },
      { type: "select", name: "css_style", label: "CSS Style", options: [
        { value: "github", label: "GitHub Style" },
        { value: "minimal", label: "Minimal" },
        { value: "none", label: "No CSS" }
      ]},
      { type: "checkbox", name: "include_css", label: "Include CSS", defaultChecked: true }
    ]
  },
  regex_tester: {
    name: "Regex Tester",
    description: "Test and debug regular expressions with real-time results",
    icon: "🔍",
    color: "bg-cyan-500",
    inputs: [
      { type: "text", name: "regex_pattern", label: "Regular Expression Pattern", placeholder: "\\b\\w+\\b", required: true },
      { type: "textarea", name: "test_text", label: "Test Text", placeholder: "Enter text to test against the regex...", required: true },
      { type: "checkbox", name: "flags", label: "Regex Flags", options: [
        { value: "ignorecase", label: "Ignore Case" },
        { value: "multiline", label: "Multiline" },
        { value: "dotall", label: "Dot All" },
        { value: "verbose", label: "Verbose" }
      ]},
      { type: "text", name: "replacement", label: "Replacement Text", placeholder: "Optional replacement text" }
    ]
  },
  base64_converter: {
    name: "Base64 Encoder/Decoder",
    description: "Encode text to Base64 or decode Base64 to text",
    icon: "🔤",
    color: "bg-gray-500",
    inputs: [
      { type: "select", name: "action", label: "Action", options: [
        { value: "encode", label: "Encode to Base64" },
        { value: "decode", label: "Decode from Base64" }
      ], required: true },
      { type: "textarea", name: "input_text", label: "Input Text", placeholder: "Enter text to encode/decode...", required: true },
      { type: "text", name: "input_encoding", label: "Input Encoding", placeholder: "utf-8", defaultValue: "utf-8" }
    ]
  },
  random_data_generator: {
    name: "Random Data Generator",
    description: "Generate fake names, emails, addresses, and JSON data",
    icon: "🎲",
    color: "bg-purple-500",
    inputs: [
      { type: "select", name: "data_type", label: "Data Type", options: [
        { value: "names", label: "Names" },
        { value: "emails", label: "Email Addresses" },
        { value: "addresses", label: "Addresses" },
        { value: "phones", label: "Phone Numbers" },
        { value: "json", label: "JSON Objects" }
      ], required: true },
      { type: "number", name: "count", label: "Count", placeholder: "10", min: 1, max: 1000, defaultValue: 10 },
      { type: "select", name: "locale", label: "Locale", options: [
        { value: "en_US", label: "English (US)" },
        { value: "en_GB", label: "English (UK)" },
        { value: "es_ES", label: "Spanish" },
        { value: "fr_FR", label: "French" },
        { value: "de_DE", label: "German" }
      ], defaultValue: "en_US" }
    ]
  },
  qr_code_generator: {
    name: "QR Code Generator",
    description: "Generate QR codes from text or URLs",
    icon: "📱",
    color: "bg-blue-500",
    inputs: [
      { type: "textarea", name: "qr_data", label: "QR Code Data", placeholder: "Enter text or URL...", required: true },
      { type: "number", name: "size", label: "Size", placeholder: "10", min: 1, max: 20, defaultValue: 10 },
      { type: "number", name: "border", label: "Border", placeholder: "4", min: 1, max: 10, defaultValue: 4 },
      { type: "select", name: "error_correction", label: "Error Correction", options: [
        { value: "L", label: "Low (L)" },
        { value: "M", label: "Medium (M)" },
        { value: "Q", label: "Quartile (Q)" },
        { value: "H", label: "High (H)" }
      ], defaultValue: "M" },
      { type: "select", name: "format", label: "Output Format", options: [
        { value: "PNG", label: "PNG" },
        { value: "SVG", label: "SVG" }
      ], defaultValue: "PNG" }
    ]
  },
  color_palette_generator: {
    name: "Color Palette Generator",
    description: "Extract dominant colors from images",
    icon: "🎨",
    color: "bg-pink-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*", required: true },
      { type: "number", name: "num_colors", label: "Number of Colors", placeholder: "5", min: 1, max: 20, defaultValue: 5 },
      { type: "select", name: "color_format", label: "Color Format", options: [
        { value: "hex", label: "Hex (#FF0000)" },
        { value: "rgb", label: "RGB (255, 0, 0)" },
        { value: "hsl", label: "HSL (0°, 100%, 50%)" }
      ], defaultValue: "hex" }
    ]
  },
  website_status_checker: {
    name: "Website Status Checker",
    description: "Check if a website is up and get response details",
    icon: "🌐",
    color: "bg-blue-500",
    inputs: [
      { type: "text", name: "url", label: "Website URL", placeholder: "https://example.com", required: true },
      { type: "number", name: "timeout", label: "Timeout (seconds)", placeholder: "10", min: 1, max: 60, defaultValue: 10 },
      { type: "checkbox", name: "follow_redirects", label: "Follow Redirects", defaultChecked: true }
    ]
  },
  password_generator: {
    name: "Password Generator",
    description: "Generate secure, random passwords with customizable options",
    icon: "🔑",
    color: "bg-green-600",
    inputs: [
      { type: "number", name: "length", label: "Password Length", placeholder: "12", min: 4, max: 128, defaultValue: 12 },
      { type: "checkbox", name: "include_uppercase", label: "Include Uppercase Letters", defaultChecked: true },
      { type: "checkbox", name: "include_lowercase", label: "Include Lowercase Letters", defaultChecked: true },
      { type: "checkbox", name: "include_numbers", label: "Include Numbers", defaultChecked: true },
      { type: "checkbox", name: "include_symbols", label: "Include Symbols", defaultChecked: true },
      { type: "text", name: "exclude_chars", label: "Exclude Characters", placeholder: "Characters to exclude" },
      { type: "number", name: "count", label: "Number of Passwords", placeholder: "1", min: 1, max: 50, defaultValue: 1 }
    ]
  },
  email_extractor: {
    name: "Email Extractor",
    description: "Extract email addresses from text or files",
    icon: "📧",
    color: "bg-purple-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: ".txt,.md,.csv" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter text containing email addresses..." }
    ]
  },
  url_extractor: {
    name: "URL Extractor",
    description: "Extract URLs from text or files",
    icon: "🔗",
    color: "bg-indigo-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: ".txt,.md,.csv" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter text containing URLs..." }
    ]
  },
  phone_extractor: {
    name: "Phone Number Extractor",
    description: "Extract phone numbers from text or files",
    icon: "📞",
    color: "bg-orange-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: ".txt,.md,.csv" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter text containing phone numbers..." },
      { type: "select", name: "country_code", label: "Country Code", options: [
        { value: "US", label: "United States" },
        { value: "UK", label: "United Kingdom" },
        { value: "CA", label: "Canada" },
        { value: "AU", label: "Australia" },
        { value: "DE", label: "Germany" },
        { value: "FR", label: "France" },
        { value: "GENERIC", label: "Generic (All Countries)" }
      ], defaultValue: "US" }
    ]
  },
  credit_card_extractor: {
    name: "Credit Card Extractor",
    description: "Extract credit card numbers from text or files",
    icon: "💳",
    color: "bg-red-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: ".txt,.md,.csv" },
      { type: "textarea", name: "text_input", label: "Or paste text", placeholder: "Enter text containing credit card numbers..." }
    ]
  },

  // New Tools from Toollist.md
  qr_code_reader: {
    name: "QR Code Reader",
    description: "Decode QR codes from uploaded images",
    icon: "📱",
    color: "bg-purple-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*", required: true }
    ]
  },
  file_type_detector: {
    name: "File Type Detector",
    description: "Detect MIME type and extension of uploaded files",
    icon: "🔍",
    color: "bg-blue-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: "*", required: true }
    ]
  },
  image_to_pdf: {
    name: "Image to PDF",
    description: "Convert multiple images into a single PDF",
    icon: "📄",
    color: "bg-green-500",
    inputs: [
      { type: "file", name: "files", label: "Upload Images", accept: "image/*", multiple: true, required: true },
      { type: "select", name: "page_size", label: "Page Size", options: [
        { value: "A4", label: "A4" },
        { value: "A3", label: "A3" },
        { value: "A5", label: "A5" },
        { value: "Letter", label: "Letter" },
        { value: "Legal", label: "Legal" }
      ], required: true },
      { type: "select", name: "orientation", label: "Orientation", options: [
        { value: "portrait", label: "Portrait" },
        { value: "landscape", label: "Landscape" }
      ], required: true },
      { type: "select", name: "fit_mode", label: "Fit Mode", options: [
        { value: "fit", label: "Fit (maintain aspect ratio)" },
        { value: "fill", label: "Fill (may crop)" },
        { value: "stretch", label: "Stretch (distort)" }
      ], required: true },
      { type: "number", name: "quality", label: "Quality (1-100)", placeholder: "95", min: 1, max: 100 }
    ]
  },
  pdf_page_extractor: {
    name: "PDF Page Extractor",
    description: "Extract or split specific pages from PDFs",
    icon: "📄",
    color: "bg-orange-500",
    inputs: [
      { type: "file", name: "file", label: "Upload PDF", accept: ".pdf", required: true },
      { type: "select", name: "extract_mode", label: "Extract Mode", options: [
        { value: "specific", label: "Specific Pages" },
        { value: "range", label: "Page Range" },
        { value: "all", label: "All Pages" }
      ], required: true },
      { type: "text", name: "pages", label: "Pages to Extract", placeholder: "1,3,5 or 1-5 or leave empty for all", required: false }
    ]
  },
  text_to_pdf: {
    name: "Text to PDF",
    description: "Convert plain text to styled PDF",
    icon: "📄",
    color: "bg-indigo-500",
    inputs: [
      { type: "textarea", name: "text_content", label: "Text Content", placeholder: "Enter your text here...", required: true },
      { type: "text", name: "title", label: "Title (optional)", placeholder: "Document title" },
      { type: "select", name: "page_size", label: "Page Size", options: [
        { value: "A4", label: "A4" },
        { value: "A3", label: "A3" },
        { value: "A5", label: "A5" },
        { value: "Letter", label: "Letter" },
        { value: "Legal", label: "Legal" }
      ], required: true },
      { type: "select", name: "font_family", label: "Font Family", options: [
        { value: "Helvetica", label: "Helvetica" },
        { value: "Times-Roman", label: "Times Roman" },
        { value: "Courier", label: "Courier" }
      ], required: true },
      { type: "number", name: "font_size", label: "Font Size", placeholder: "12", min: 8, max: 72 },
      { type: "select", name: "alignment", label: "Text Alignment", options: [
        { value: "left", label: "Left" },
        { value: "center", label: "Center" },
        { value: "right", label: "Right" },
        { value: "justify", label: "Justify" }
      ], required: true },
      { type: "number", name: "line_spacing", label: "Line Spacing", placeholder: "1.2", min: 0.5, max: 3.0, step: 0.1 }
    ]
  },
  watermark_adder: {
    name: "Watermark Adder",
    description: "Add logos or text watermarks to images",
    icon: "🖼️",
    color: "bg-pink-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*", required: true },
      { type: "select", name: "watermark_type", label: "Watermark Type", options: [
        { value: "text", label: "Text Watermark" },
        { value: "image", label: "Image Watermark" }
      ], required: true },
      { type: "text", name: "watermark_text", label: "Watermark Text", placeholder: "WATERMARK", required: false },
      { type: "file", name: "watermark_file", label: "Watermark Image", accept: "image/*", required: false },
      { type: "select", name: "position", label: "Position", options: [
        { value: "top-left", label: "Top Left" },
        { value: "top-center", label: "Top Center" },
        { value: "top-right", label: "Top Right" },
        { value: "center-left", label: "Center Left" },
        { value: "center", label: "Center" },
        { value: "center-right", label: "Center Right" },
        { value: "bottom-left", label: "Bottom Left" },
        { value: "bottom-center", label: "Bottom Center" },
        { value: "bottom-right", label: "Bottom Right" }
      ], required: true },
      { type: "number", name: "opacity", label: "Opacity (%)", placeholder: "50", min: 1, max: 100 },
      { type: "number", name: "font_size", label: "Font Size (for text)", placeholder: "24", min: 8, max: 200 }
    ]
  },

  // Email Tools Fleet
    email_verifier: {
      name: "Email Verifier",
      description: "Advanced email validation with syntax, domain, MX, SMTP, and disposable domain checks",
      icon: "📧",
      color: "bg-blue-500",
      inputs: [
        { type: "text", name: "email", label: "Email Address", placeholder: "example@domain.com", required: true },
        { type: "checkbox", name: "deep_check", label: "Deep Check (includes SMTP)", defaultChecked: true },
        { type: "select", name: "check_level", label: "Verification Level", options: [
          { value: "quick", label: "Quick (Syntax + Domain)" },
          { value: "standard", label: "Standard (+ MX Records)" },
          { value: "deep", label: "Deep (+ SMTP Check)" }
        ], defaultValue: "standard" }
      ]
    },
  bulk_email_verifier: {
    name: "Bulk Email Verifier",
    description: "Advanced bulk email verification with parallel processing and detailed analytics",
    icon: "📋",
    color: "bg-green-500",
    inputs: [
      { type: "file", name: "file", label: "Upload CSV File", accept: ".csv", required: true },
      { type: "text", name: "email_column", label: "Email Column Name", placeholder: "email", required: true },
      { type: "select", name: "verification_mode", label: "Verification Mode", options: [
        { value: "quick", label: "Quick Mode (Fast, no SMTP)" },
        { value: "standard", label: "Standard Mode (MX + Syntax)" },
        { value: "deep", label: "Deep Mode (Full SMTP check)" }
      ], defaultValue: "standard" },
      { type: "number", name: "max_workers", label: "Max Workers", placeholder: "10", min: 1, max: 50, defaultValue: 10 },
      { type: "checkbox", name: "include_quality_scores", label: "Include Quality Scores", defaultChecked: true }
    ]
  },
  email_template_builder: {
    name: "HTML Email Template Builder",
    description: "Create responsive HTML email templates with drag-and-drop editor",
    icon: "🎨",
    color: "bg-purple-500",
    inputs: [
      { type: "select", name: "template_type", label: "Template Type", options: [
        { value: "blank", label: "Blank Template" },
        { value: "newsletter", label: "Newsletter" },
        { value: "promotional", label: "Promotional" },
        { value: "transactional", label: "Transactional" },
        { value: "welcome", label: "Welcome Email" }
      ], required: true },
      { type: "text", name: "template_name", label: "Template Name", placeholder: "My Email Template", required: true },
      { type: "checkbox", name: "responsive", label: "Responsive Design", defaultChecked: true },
      { type: "checkbox", name: "dark_mode", label: "Dark Mode Support", defaultChecked: true }
    ]
  },
  email_preview: {
    name: "Email Preview Tool",
    description: "Preview HTML emails across different clients and devices",
    icon: "👁️",
    color: "bg-indigo-500",
    inputs: [
      { type: "file", name: "file", label: "Upload HTML File", accept: ".html", required: false },
      { type: "textarea", name: "html_content", label: "Or paste HTML content", placeholder: "<html>...</html>", required: false },
      { type: "select", name: "preview_client", label: "Email Client", options: [
        { value: "all", label: "All Clients" },
        { value: "gmail", label: "Gmail" },
        { value: "outlook", label: "Outlook" },
        { value: "apple_mail", label: "Apple Mail" },
        { value: "yahoo", label: "Yahoo Mail" }
      ], required: true },
      { type: "select", name: "device", label: "Device", options: [
        { value: "all", label: "All Devices" },
        { value: "desktop", label: "Desktop" },
        { value: "mobile", label: "Mobile" },
        { value: "tablet", label: "Tablet" }
      ], required: true }
    ]
  },
  email_header_analyzer: {
    name: "Email Header Analyzer",
    description: "Analyze email headers for SPF, DKIM, DMARC, and spam score",
    icon: "🔍",
    color: "bg-orange-500",
    inputs: [
      { type: "file", name: "file", label: "Upload Email File", accept: ".eml,.msg", required: false },
      { type: "textarea", name: "header_content", label: "Or paste email headers", placeholder: "Received: from...", required: false },
      { type: "checkbox", name: "check_spf", label: "Check SPF", defaultChecked: true },
      { type: "checkbox", name: "check_dkim", label: "Check DKIM", defaultChecked: true },
      { type: "checkbox", name: "check_dmarc", label: "Check DMARC", defaultChecked: true },
      { type: "checkbox", name: "calculate_spam_score", label: "Calculate Spam Score", defaultChecked: true }
    ]
  },
  email_formatter: {
    name: "Email Formatter",
    description: "Clean, normalize, and deduplicate email lists",
    icon: "🧹",
    color: "bg-teal-500",
    inputs: [
      { type: "file", name: "file", label: "Upload File", accept: ".txt,.csv", required: false },
      { type: "textarea", name: "email_list", label: "Or paste email list", placeholder: "email1@example.com\nemail2@example.com", required: false },
      { type: "checkbox", name: "remove_duplicates", label: "Remove Duplicates", defaultChecked: true },
      { type: "checkbox", name: "normalize_case", label: "Normalize Case (lowercase)", defaultChecked: true },
      { type: "checkbox", name: "remove_whitespace", label: "Remove Whitespace", defaultChecked: true },
      { type: "checkbox", name: "validate_syntax", label: "Validate Syntax", defaultChecked: true },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "txt", label: "Text File (.txt)" },
        { value: "csv", label: "CSV File (.csv)" },
        { value: "json", label: "JSON File (.json)" }
      ], required: true }
    ]
  },

  // Network Tools Suite
  ping_tester: {
    name: "Ping Tester",
    description: "Test network connectivity and measure latency to hosts",
    icon: "📡",
    color: "bg-blue-600",
    inputs: [
      { type: "text", name: "target", label: "Target Host/IP", placeholder: "google.com", required: true },
      { type: "number", name: "count", label: "Packet Count", placeholder: "4", min: 1, max: 100 },
      { type: "number", name: "timeout", label: "Timeout (seconds)", placeholder: "5", min: 1, max: 30 },
      { type: "number", name: "packet_size", label: "Packet Size (bytes)", placeholder: "32", min: 1, max: 65507 }
    ]
  },
  port_scanner: {
    name: "Port Scanner",
    description: "Scan for open ports on target hosts and services",
    icon: "🔍",
    color: "bg-red-600",
    inputs: [
      { type: "text", name: "target", label: "Target Host/IP", placeholder: "example.com", required: true },
      { type: "text", name: "port_range", label: "Port Range", placeholder: "1-1000", required: true },
      { type: "select", name: "scan_type", label: "Scan Type", options: [
        { value: "tcp", label: "TCP" },
        { value: "udp", label: "UDP" },
        { value: "both", label: "Both" }
      ] },
      { type: "number", name: "timeout", label: "Timeout (seconds)", placeholder: "3", min: 1, max: 30 }
    ]
  },
  dns_lookup: {
    name: "DNS Lookup",
    description: "Resolve domain names and query DNS records",
    icon: "🌐",
    color: "bg-green-600",
    inputs: [
      { type: "text", name: "query", label: "Domain/IP", placeholder: "google.com", required: true },
      { type: "select", name: "record_type", label: "Record Type", options: [
        { value: "A", label: "A (IPv4)" },
        { value: "AAAA", label: "AAAA (IPv6)" },
        { value: "CNAME", label: "CNAME" },
        { value: "MX", label: "MX (Mail)" },
        { value: "NS", label: "NS (Nameserver)" },
        { value: "TXT", label: "TXT" },
        { value: "SOA", label: "SOA" }
      ] },
      { type: "text", name: "server", label: "DNS Server (optional)", placeholder: "8.8.8.8" }
    ]
  },
  traceroute: {
    name: "Traceroute",
    description: "Trace network path and identify routing hops",
    icon: "🛤️",
    color: "bg-purple-600",
    inputs: [
      { type: "text", name: "target", label: "Target Host/IP", placeholder: "google.com", required: true },
      { type: "number", name: "max_hops", label: "Max Hops", placeholder: "30", min: 1, max: 64 },
      { type: "number", name: "timeout", label: "Timeout (seconds)", placeholder: "5", min: 1, max: 30 },
      { type: "select", name: "protocol", label: "Protocol", options: [
        { value: "icmp", label: "ICMP" },
        { value: "udp", label: "UDP" },
        { value: "tcp", label: "TCP" }
      ] }
    ]
  },
  bandwidth_tester: {
    name: "Bandwidth Tester",
    description: "Test network bandwidth and internet speed",
    icon: "⚡",
    color: "bg-yellow-600",
    inputs: [
      { type: "select", name: "test_type", label: "Test Type", options: [
        { value: "download", label: "Download" },
        { value: "upload", label: "Upload" },
        { value: "both", label: "Both" }
      ] },
      { type: "number", name: "duration", label: "Duration (seconds)", placeholder: "10", min: 5, max: 60 },
      { type: "select", name: "server_location", label: "Server Location", options: [
        { value: "auto", label: "Auto" },
        { value: "us", label: "United States" },
        { value: "eu", label: "Europe" },
        { value: "asia", label: "Asia" }
      ] }
    ]
  },

  // Web Development Tools Suite
  css_minifier: {
    name: "CSS Minifier",
    description: "Minify CSS code for production deployment",
    icon: "🎨",
    color: "bg-pink-600",
    inputs: [
      { type: "textarea", name: "css_code", label: "CSS Code", placeholder: "/* Your CSS code here */", required: true },
      { type: "checkbox", name: "remove_comments", label: "Remove Comments", defaultChecked: true },
      { type: "checkbox", name: "remove_whitespace", label: "Remove Whitespace", defaultChecked: true }
    ]
  },
  javascript_minifier: {
    name: "JavaScript Minifier",
    description: "Minify JavaScript code for production deployment",
    icon: "⚡",
    color: "bg-orange-600",
    inputs: [
      { type: "textarea", name: "js_code", label: "JavaScript Code", placeholder: "// Your JavaScript code here", required: true },
      { type: "checkbox", name: "remove_comments", label: "Remove Comments", defaultChecked: true },
      { type: "checkbox", name: "remove_whitespace", label: "Remove Whitespace", defaultChecked: true },
      { type: "checkbox", name: "mangle_variables", label: "Mangle Variables" }
    ]
  },
  html_validator: {
    name: "HTML Validator",
    description: "Validate HTML markup and check for errors",
    icon: "✅",
    color: "bg-green-600",
    inputs: [
      { type: "textarea", name: "html_code", label: "HTML Code", placeholder: "<!DOCTYPE html>...", required: true },
      { type: "checkbox", name: "check_accessibility", label: "Check Accessibility", defaultChecked: true },
      { type: "checkbox", name: "check_seo", label: "Check SEO", defaultChecked: true },
      { type: "checkbox", name: "check_performance", label: "Check Performance", defaultChecked: true }
    ]
  },
  base64_encoder: {
    name: "Base64 Encoder/Decoder",
    description: "Encode and decode Base64 strings",
    icon: "🔤",
    color: "bg-indigo-600",
    inputs: [
      { type: "select", name: "action", label: "Action", options: [
        { value: "encode", label: "Encode" },
        { value: "decode", label: "Decode" }
      ] },
      { type: "textarea", name: "input_text", label: "Input Text", placeholder: "Enter text to encode/decode", required: true },
      { type: "select", name: "format_output", label: "Output Format", options: [
        { value: "text", label: "Text" },
        { value: "json", label: "JSON" },
        { value: "url_safe", label: "URL Safe" }
      ] }
    ]
  },
  url_shortener: {
    name: "URL Shortener",
    description: "Create short URLs and manage redirects",
    icon: "🔗",
    color: "bg-teal-600",
    inputs: [
      { type: "select", name: "action", label: "Action", options: [
        { value: "shorten", label: "Shorten URL" },
        { value: "expand", label: "Expand URL" },
        { value: "manage", label: "Manage URL" }
      ] },
      { type: "text", name: "original_url", label: "Original URL", placeholder: "https://example.com" },
      { type: "text", name: "custom_alias", label: "Custom Alias (optional)", placeholder: "my-link" },
      { type: "number", name: "expiration_days", label: "Expiration (days)", placeholder: "365", min: 1, max: 3650 }
    ]
  },

  // Data Analysis Tools Suite
  statistical_analyzer: {
    name: "Statistical Analyzer",
    description: "Analyze data and generate statistical insights",
    icon: "📊",
    color: "bg-blue-700",
    inputs: [
      { type: "file", name: "file", label: "Upload Data File", accept: ".csv,.xlsx,.json", required: true },
      { type: "select", name: "data_type", label: "Data Type", options: [
        { value: "csv", label: "CSV" },
        { value: "excel", label: "Excel" },
        { value: "json", label: "JSON" }
      ] },
      { type: "select", name: "analysis_type", label: "Analysis Type", options: [
        { value: "descriptive", label: "Descriptive Statistics" },
        { value: "correlation", label: "Correlation Analysis" },
        { value: "regression", label: "Regression Analysis" }
      ] }
    ]
  },
  data_cleaner: {
    name: "Data Cleaner",
    description: "Clean and preprocess datasets for analysis",
    icon: "🧹",
    color: "bg-green-700",
    inputs: [
      { type: "file", name: "file", label: "Upload Data File", accept: ".csv,.xlsx,.json", required: true },
      { type: "select", name: "data_type", label: "Data Type", options: [
        { value: "csv", label: "CSV" },
        { value: "excel", label: "Excel" },
        { value: "json", label: "JSON" }
      ] },
      { type: "textarea", name: "cleaning_options", label: "Cleaning Options (JSON)", placeholder: '{"remove_duplicates": true, "missing_strategy": "drop"}' }
    ]
  },
  chart_generator: {
    name: "Chart Generator",
    description: "Generate various types of charts and visualizations",
    icon: "📈",
    color: "bg-purple-700",
    inputs: [
      { type: "file", name: "file", label: "Upload Data File", accept: ".csv,.xlsx,.json", required: true },
      { type: "select", name: "data_type", label: "Data Type", options: [
        { value: "csv", label: "CSV" },
        { value: "excel", label: "Excel" },
        { value: "json", label: "JSON" }
      ] },
      { type: "select", name: "chart_type", label: "Chart Type", options: [
        { value: "bar", label: "Bar Chart" },
        { value: "line", label: "Line Chart" },
        { value: "pie", label: "Pie Chart" },
        { value: "scatter", label: "Scatter Plot" },
        { value: "histogram", label: "Histogram" }
      ] },
      { type: "text", name: "title", label: "Chart Title", placeholder: "My Chart" }
    ]
  },
  data_exporter: {
    name: "Data Exporter",
    description: "Export data in various formats (CSV, JSON, Excel)",
    icon: "📤",
    color: "bg-red-700",
    inputs: [
      { type: "file", name: "file", label: "Upload Data File", accept: ".csv,.xlsx,.json", required: true },
      { type: "select", name: "input_format", label: "Input Format", options: [
        { value: "csv", label: "CSV" },
        { value: "excel", label: "Excel" },
        { value: "json", label: "JSON" }
      ] },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "csv", label: "CSV" },
        { value: "json", label: "JSON" },
        { value: "excel", label: "Excel" },
        { value: "xml", label: "XML" }
      ] },
      { type: "text", name: "filename", label: "Filename", placeholder: "export_data" }
    ]
  },
  data_merger: {
    name: "Data Merger",
    description: "Merge multiple datasets efficiently",
    icon: "🔗",
    color: "bg-indigo-700",
    inputs: [
      { type: "file", name: "files", label: "Upload Data Files", accept: ".csv,.xlsx,.json", multiple: true, required: true },
      { type: "select", name: "merge_type", label: "Merge Type", options: [
        { value: "inner", label: "Inner Join" },
        { value: "outer", label: "Outer Join" },
        { value: "left", label: "Left Join" },
        { value: "right", label: "Right Join" }
      ] },
      { type: "text", name: "merge_keys", label: "Merge Keys (comma-separated)", placeholder: "id,name" },
      { type: "select", name: "data_type", label: "Data Type", options: [
        { value: "csv", label: "CSV" },
        { value: "excel", label: "Excel" },
        { value: "json", label: "JSON" }
      ] }
    ]
  },

  // Content Creation Tools Suite
  blog_post_generator: {
    name: "Blog Post Generator",
    description: "Generate professional blog post content",
    icon: "📝",
    color: "bg-pink-700",
    inputs: [
      { type: "text", name: "topic", label: "Blog Topic", placeholder: "Artificial Intelligence", required: true },
      { type: "select", name: "post_type", label: "Post Type", options: [
        { value: "informative", label: "Informative" },
        { value: "tutorial", label: "Tutorial" },
        { value: "review", label: "Review" },
        { value: "news", label: "News" }
      ] },
      { type: "number", name: "word_count", label: "Word Count", placeholder: "500", min: 100, max: 2000 },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "professional", label: "Professional" },
        { value: "casual", label: "Casual" },
        { value: "friendly", label: "Friendly" },
        { value: "authoritative", label: "Authoritative" }
      ] },
      { type: "checkbox", name: "include_seo", label: "Include SEO Elements", defaultChecked: true }
    ]
  },
  social_media_generator: {
    name: "Social Media Generator",
    description: "Generate posts for different social platforms",
    icon: "📱",
    color: "bg-blue-800",
    inputs: [
      { type: "select", name: "content_type", label: "Content Type", options: [
        { value: "promotional", label: "Promotional" },
        { value: "educational", label: "Educational" },
        { value: "entertaining", label: "Entertaining" },
        { value: "news", label: "News" }
      ] },
      { type: "select", name: "platform", label: "Platform", options: [
        { value: "facebook", label: "Facebook" },
        { value: "twitter", label: "Twitter" },
        { value: "instagram", label: "Instagram" },
        { value: "linkedin", label: "LinkedIn" }
      ] },
      { type: "text", name: "topic", label: "Topic", placeholder: "New product launch", required: true },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "friendly", label: "Friendly" },
        { value: "professional", label: "Professional" },
        { value: "casual", label: "Casual" },
        { value: "enthusiastic", label: "Enthusiastic" }
      ] },
      { type: "checkbox", name: "include_hashtags", label: "Include Hashtags", defaultChecked: true }
    ]
  },
  email_template_generator: {
    name: "Email Template Generator",
    description: "Generate professional email templates",
    icon: "✉️",
    color: "bg-green-800",
    inputs: [
      { type: "select", name: "email_type", label: "Email Type", options: [
        { value: "business", label: "Business" },
        { value: "marketing", label: "Marketing" },
        { value: "follow_up", label: "Follow-up" },
        { value: "thank_you", label: "Thank You" }
      ] },
      { type: "text", name: "purpose", label: "Email Purpose", placeholder: "Project update", required: true },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "professional", label: "Professional" },
        { value: "friendly", label: "Friendly" },
        { value: "formal", label: "Formal" },
        { value: "casual", label: "Casual" }
      ] },
      { type: "select", name: "recipient_type", label: "Recipient Type", options: [
        { value: "client", label: "Client" },
        { value: "colleague", label: "Colleague" },
        { value: "customer", label: "Customer" },
        { value: "prospect", label: "Prospect" }
      ] }
    ]
  },
  // Content Creation Tools Suite
  blog_post_generator: {
    name: "Blog Post Generator",
    description: "Generate professional blog post content",
    icon: "📝",
    color: "bg-pink-700",
    inputs: [
      { type: "text", name: "topic", label: "Blog Topic", placeholder: "Artificial Intelligence", required: true },
      { type: "select", name: "post_type", label: "Post Type", options: [
        { value: "informative", label: "Informative" },
        { value: "tutorial", label: "Tutorial" },
        { value: "review", label: "Review" },
        { value: "news", label: "News" }
      ] },
      { type: "number", name: "word_count", label: "Word Count", placeholder: "500", min: 100, max: 2000 },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "professional", label: "Professional" },
        { value: "casual", label: "Casual" },
        { value: "friendly", label: "Friendly" },
        { value: "authoritative", label: "Authoritative" }
      ] },
      { type: "checkbox", name: "include_seo", label: "Include SEO Elements", defaultChecked: true }
    ]
  },
  social_media_generator: {
    name: "Social Media Generator",
    description: "Generate posts for different social platforms",
    icon: "📱",
    color: "bg-blue-800",
    inputs: [
      { type: "select", name: "content_type", label: "Content Type", options: [
        { value: "promotional", label: "Promotional" },
        { value: "educational", label: "Educational" },
        { value: "entertaining", label: "Entertaining" },
        { value: "news", label: "News" }
      ] },
      { type: "select", name: "platform", label: "Platform", options: [
        { value: "facebook", label: "Facebook" },
        { value: "twitter", label: "Twitter" },
        { value: "instagram", label: "Instagram" },
        { value: "linkedin", label: "LinkedIn" }
      ] },
      { type: "text", name: "topic", label: "Topic", placeholder: "New product launch", required: true },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "friendly", label: "Friendly" },
        { value: "professional", label: "Professional" },
        { value: "casual", label: "Casual" },
        { value: "enthusiastic", label: "Enthusiastic" }
      ] },
      { type: "checkbox", name: "include_hashtags", label: "Include Hashtags", defaultChecked: true }
    ]
  },
  email_template_generator: {
    name: "Email Template Generator",
    description: "Generate professional email templates",
    icon: "✉️",
    color: "bg-green-800",
    inputs: [
      { type: "select", name: "email_type", label: "Email Type", options: [
        { value: "business", label: "Business" },
        { value: "marketing", label: "Marketing" },
        { value: "follow_up", label: "Follow-up" },
        { value: "thank_you", label: "Thank You" }
      ] },
      { type: "text", name: "purpose", label: "Email Purpose", placeholder: "Project update", required: true },
      { type: "select", name: "tone", label: "Tone", options: [
        { value: "professional", label: "Professional" },
        { value: "friendly", label: "Friendly" },
        { value: "formal", label: "Formal" },
        { value: "casual", label: "Casual" }
      ] },
      { type: "select", name: "recipient_type", label: "Recipient Type", options: [
        { value: "client", label: "Client" },
        { value: "colleague", label: "Colleague" },
        { value: "customer", label: "Customer" },
        { value: "prospect", label: "Prospect" }
      ] }
    ]
  },
  content_planner: {
    name: "Content Planner",
    description: "Plan and organize content strategy",
    icon: "📅",
    color: "bg-purple-800",
    inputs: [
      { type: "select", name: "content_type", label: "Content Type", options: [
        { value: "blog", label: "Blog" },
        { value: "social_media", label: "Social Media" },
        { value: "email", label: "Email" },
        { value: "video", label: "Video" }
      ] },
      { type: "text", name: "topic", label: "Topic", placeholder: "Digital Marketing", required: true },
      { type: "number", name: "duration", label: "Duration (days)", placeholder: "30", min: 7, max: 365 },
      { type: "select", name: "frequency", label: "Posting Frequency", options: [
        { value: "daily", label: "Daily" },
        { value: "weekly", label: "Weekly" },
        { value: "bi-weekly", label: "Bi-weekly" },
        { value: "monthly", label: "Monthly" }
      ] },
      { type: "select", name: "target_audience", label: "Target Audience", options: [
        { value: "general", label: "General" },
        { value: "professionals", label: "Professionals" },
        { value: "students", label: "Students" },
        { value: "businesses", label: "Businesses" }
      ] }
    ]
  },
  lorem_ipsum_generator: {
    name: "Lorem Ipsum Generator",
    description: "Generate placeholder text for design and development",
    icon: "📄",
    color: "bg-gray-600",
    inputs: [
      { type: "select", name: "text_type", label: "Text Type", options: [
        { value: "paragraph", label: "Paragraph" },
        { value: "sentence", label: "Sentence" },
        { value: "word", label: "Word" },
        { value: "title", label: "Title" }
      ], required: true, defaultValue: "paragraph" },
      { type: "number", name: "count", label: "Count", placeholder: "1", min: 1, max: 20, defaultValue: 1, required: true },
      { type: "select", name: "length", label: "Length", options: [
        { value: "short", label: "Short" },
        { value: "medium", label: "Medium" },
        { value: "long", label: "Long" }
      ], defaultValue: "medium" },
      { type: "select", name: "language", label: "Language", options: [
        { value: "latin", label: "Latin" },
        { value: "english", label: "English" },
        { value: "mixed", label: "Mixed" }
      ], defaultValue: "latin" }
    ]
  },

  // Audio Tools Suite
  audio_converter: {
    name: "Audio Converter",
    description: "Convert audio files between different formats",
    icon: "🎵",
    color: "bg-purple-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Audio File", accept: "audio/*", required: true },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "mp3", label: "MP3" },
        { value: "wav", label: "WAV" },
        { value: "flac", label: "FLAC" },
        { value: "aac", label: "AAC" },
        { value: "ogg", label: "OGG" }
      ] },
      { type: "number", name: "bitrate", label: "Bitrate (kbps)", placeholder: "320", min: 64, max: 320 },
      { type: "number", name: "sample_rate", label: "Sample Rate (Hz)", placeholder: "44100", min: 8000, max: 192000 }
    ]
  },
  audio_compressor: {
    name: "Audio Compressor",
    description: "Compress audio files to reduce file size",
    icon: "🗜️",
    color: "bg-blue-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Audio File", accept: "audio/*", required: true },
      { type: "number", name: "compression_ratio", label: "Compression Ratio (%)", placeholder: "50", min: 10, max: 90, defaultValue: 50 },
      { type: "select", name: "quality", label: "Quality", options: [
        { value: "low", label: "Low" },
        { value: "medium", label: "Medium" },
        { value: "high", label: "High" }
      ], defaultValue: "medium" },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "mp3", label: "MP3" },
        { value: "wav", label: "WAV" },
        { value: "flac", label: "FLAC" },
        { value: "ogg", label: "OGG" }
      ], defaultValue: "mp3" }
    ]
  },
  audio_analyzer: {
    name: "Audio Analyzer",
    description: "Analyze audio files and extract detailed information",
    icon: "📊",
    color: "bg-green-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Audio File", accept: "audio/*", required: true },
      { type: "checkbox", name: "analyze_frequency", label: "Analyze Frequency Spectrum", defaultChecked: true },
      { type: "checkbox", name: "analyze_loudness", label: "Analyze Loudness", defaultChecked: true },
      { type: "checkbox", name: "analyze_dynamics", label: "Analyze Dynamics", defaultChecked: true },
      { type: "checkbox", name: "analyze_spectral", label: "Analyze Spectral Content", defaultChecked: true }
    ]
  },
  audio_noise_reducer: {
    name: "Audio Noise Reducer",
    description: "Reduce background noise from audio recordings",
    icon: "🔇",
    color: "bg-red-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Audio File", accept: "audio/*", required: true },
      { type: "number", name: "noise_reduction", label: "Noise Reduction (%)", placeholder: "50", min: 0, max: 100 },
      { type: "number", name: "sensitivity", label: "Sensitivity", placeholder: "0.5", min: 0, max: 1 },
      { type: "checkbox", name: "preserve_speech", label: "Preserve Speech Quality", defaultChecked: true },
      { type: "checkbox", name: "reduce_hum", label: "Reduce Hum/Buzz", defaultChecked: true }
    ]
  },
  audio_merger: {
    name: "Audio Merger",
    description: "Merge multiple audio files into one",
    icon: "🔗",
    color: "bg-indigo-600",
    inputs: [
      { type: "file", name: "files", label: "Upload Audio Files", accept: "audio/*", multiple: true, required: true },
      { type: "select", name: "merge_type", label: "Merge Type", options: [
        { value: "sequential", label: "Sequential" },
        { value: "overlay", label: "Overlay" },
        { value: "mix", label: "Mix" }
      ] },
      { type: "number", name: "fade_in", label: "Fade In (ms)", placeholder: "100", min: 0, max: 5000 },
      { type: "number", name: "fade_out", label: "Fade Out (ms)", placeholder: "100", min: 0, max: 5000 },
      { type: "number", name: "gap", label: "Gap Between Files (ms)", placeholder: "0", min: 0, max: 10000 }
    ]
  },

  // Video Tools Suite
  video_converter: {
    name: "Video Converter",
    description: "Convert video files between different formats",
    icon: "🎬",
    color: "bg-red-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Video File", accept: "video/*", required: true },
      { type: "select", name: "output_format", label: "Output Format", options: [
        { value: "mp4", label: "MP4" },
        { value: "avi", label: "AVI" },
        { value: "mov", label: "MOV" },
        { value: "mkv", label: "MKV" },
        { value: "webm", label: "WebM" }
      ] },
      { type: "select", name: "quality", label: "Quality", options: [
        { value: "high", label: "High" },
        { value: "medium", label: "Medium" },
        { value: "low", label: "Low" }
      ] },
      { type: "number", name: "bitrate", label: "Bitrate (Mbps)", placeholder: "5", min: 0.5, max: 50 }
    ]
  },
  video_compressor: {
    name: "Video Compressor",
    description: "Compress video files to reduce file size",
    icon: "🗜️",
    color: "bg-orange-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Video File", accept: "video/*", required: true },
      { type: "select", name: "compression_level", label: "Compression Level", options: [
        { value: "low", label: "Low (High Quality)" },
        { value: "medium", label: "Medium" },
        { value: "high", label: "High (Small File)" }
      ] },
      { type: "number", name: "target_size", label: "Target Size (MB)", placeholder: "50", min: 1, max: 1000 },
      { type: "checkbox", name: "preserve_quality", label: "Preserve Visual Quality", defaultChecked: true }
    ]
  },
  video_trimmer: {
    name: "Video Trimmer",
    description: "Trim and cut video files",
    icon: "✂️",
    color: "bg-pink-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Video File", accept: "video/*", required: true },
      { type: "number", name: "start_time", label: "Start Time (seconds)", placeholder: "0", min: 0 },
      { type: "number", name: "end_time", label: "End Time (seconds)", placeholder: "60", min: 1 },
      { type: "checkbox", name: "precise_cut", label: "Precise Cut", defaultChecked: true },
      { type: "checkbox", name: "preserve_audio", label: "Preserve Audio Sync", defaultChecked: true }
    ]
  },
  video_thumbnail_generator: {
    name: "Video Thumbnail Generator",
    description: "Generate thumbnails from video files",
    icon: "🖼️",
    color: "bg-green-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Video File", accept: "video/*", required: true },
      { type: "number", name: "thumbnail_count", label: "Number of Thumbnails", placeholder: "5", min: 1, max: 20 },
      { type: "select", name: "thumbnail_size", label: "Thumbnail Size", options: [
        { value: "small", label: "Small (320x240)" },
        { value: "medium", label: "Medium (640x480)" },
        { value: "large", label: "Large (1280x720)" }
      ] },
      { type: "checkbox", name: "auto_select", label: "Auto-select Best Frames", defaultChecked: true }
    ]
  },
  video_merger: {
    name: "Video Merger",
    description: "Merge multiple video files into one",
    icon: "🔗",
    color: "bg-purple-600",
    inputs: [
      { type: "file", name: "files", label: "Upload Video Files", accept: "video/*", multiple: true, required: true },
      { type: "select", name: "merge_type", label: "Merge Type", options: [
        { value: "sequential", label: "Sequential" },
        { value: "side_by_side", label: "Side by Side" },
        { value: "picture_in_picture", label: "Picture in Picture" }
      ] },
      { type: "select", name: "output_resolution", label: "Output Resolution", options: [
        { value: "720p", label: "720p" },
        { value: "1080p", label: "1080p" },
        { value: "4k", label: "4K" }
      ] },
      { type: "checkbox", name: "smooth_transition", label: "Smooth Transitions", defaultChecked: true }
    ]
  },

  // Social Tools Suite
  social_link_analyzer: {
    name: "Social Link Analyzer",
    description: "Analyze social media links and profiles",
    icon: "🔗",
    color: "bg-blue-600",
    inputs: [
      { type: "text", name: "url", label: "Social Media URL", placeholder: "https://twitter.com/username", required: true },
      { type: "select", name: "platform", label: "Platform", options: [
        { value: "auto", label: "Auto-detect" },
        { value: "twitter", label: "Twitter" },
        { value: "facebook", label: "Facebook" },
        { value: "instagram", label: "Instagram" },
        { value: "linkedin", label: "LinkedIn" },
        { value: "youtube", label: "YouTube" }
      ] },
      { type: "checkbox", name: "analyze_metrics", label: "Analyze Metrics", defaultChecked: true },
      { type: "checkbox", name: "check_validity", label: "Check Link Validity", defaultChecked: true }
    ]
  },
  hashtag_generator: {
    name: "Hashtag Generator",
    description: "Generate relevant hashtags for social media posts",
    icon: "#️⃣",
    color: "bg-purple-600",
    inputs: [
      { type: "text", name: "text", label: "Post Content", placeholder: "Describe your post content", required: true },
      { type: "select", name: "platform", label: "Platform", options: [
        { value: "instagram", label: "Instagram" },
        { value: "twitter", label: "Twitter" },
        { value: "tiktok", label: "TikTok" },
        { value: "linkedin", label: "LinkedIn" }
      ] },
      { type: "number", name: "hashtag_count", label: "Number of Hashtags", placeholder: "10", min: 1, max: 30 },
      { type: "select", name: "style", label: "Hashtag Style", options: [
        { value: "trending", label: "Trending" },
        { value: "niche", label: "Niche-specific" },
        { value: "mixed", label: "Mixed" }
      ] }
    ]
  },

  // SEO Tools Suite
  seo_analyzer: {
    name: "SEO Analyzer",
    description: "Analyze website SEO performance and provide recommendations",
    icon: "🔍",
    color: "bg-green-600",
    inputs: [
      { type: "text", name: "url", label: "Website URL", placeholder: "https://example.com", required: true },
      { type: "checkbox", name: "analyze_meta", label: "Analyze Meta Tags", defaultChecked: true },
      { type: "checkbox", name: "analyze_content", label: "Analyze Content", defaultChecked: true },
      { type: "checkbox", name: "analyze_structure", label: "Analyze Site Structure", defaultChecked: true },
      { type: "checkbox", name: "analyze_performance", label: "Analyze Performance", defaultChecked: true }
    ]
  },
  meta_tag_generator: {
    name: "Meta Tag Generator",
    description: "Generate SEO meta tags for web pages",
    icon: "🏷️",
    color: "bg-blue-600",
    inputs: [
      { type: "text", name: "title", label: "Page Title", placeholder: "Your Page Title", required: true },
      { type: "textarea", name: "description", label: "Meta Description", placeholder: "Describe your page content", required: true },
      { type: "text", name: "keywords", label: "Keywords (comma-separated)", placeholder: "keyword1, keyword2, keyword3" },
      { type: "text", name: "author", label: "Author", placeholder: "Your Name" },
      { type: "text", name: "url", label: "Page URL", placeholder: "https://example.com/page" }
    ]
  },

  // Developer Tools Suite
  jwt_generator: {
    name: "JWT Generator",
    description: "Generate and decode JWT tokens",
    icon: "🔐",
    color: "bg-red-600",
    inputs: [
      { type: "select", name: "action", label: "Action", options: [
        { value: "generate", label: "Generate JWT" },
        { value: "decode", label: "Decode JWT" }
      ] },
      { type: "textarea", name: "payload", label: "Payload (JSON)", placeholder: '{"user_id": 123, "role": "admin"}' },
      { type: "text", name: "secret", label: "Secret Key", placeholder: "your-secret-key" },
      { type: "number", name: "expiration", label: "Expiration (hours)", placeholder: "24", min: 1, max: 8760 }
    ]
  },
  api_request_builder: {
    name: "API Request Builder",
    description: "Build and test API requests",
    icon: "🌐",
    color: "bg-indigo-600",
    inputs: [
      { type: "select", name: "method", label: "HTTP Method", options: [
        { value: "GET", label: "GET" },
        { value: "POST", label: "POST" },
        { value: "PUT", label: "PUT" },
        { value: "DELETE", label: "DELETE" },
        { value: "PATCH", label: "PATCH" }
      ] },
      { type: "text", name: "url", label: "API URL", placeholder: "https://api.example.com/endpoint", required: true },
      { type: "textarea", name: "headers", label: "Headers (JSON)", placeholder: '{"Content-Type": "application/json"}' },
      { type: "textarea", name: "body", label: "Request Body (JSON)", placeholder: '{"key": "value"}' }
    ]
  },

  // Additional Finance Tools
  budget_planner: {
    name: "Budget Planner",
    description: "Plan and track your budget",
    icon: "💰",
    color: "bg-green-600",
    inputs: [
      { type: "number", name: "income", label: "Monthly Income", placeholder: "5000", required: true },
      { type: "number", name: "rent", label: "Rent/Mortgage", placeholder: "1500" },
      { type: "number", name: "utilities", label: "Utilities", placeholder: "200" },
      { type: "number", name: "groceries", label: "Groceries", placeholder: "400" },
      { type: "number", name: "transportation", label: "Transportation", placeholder: "300" },
      { type: "number", name: "entertainment", label: "Entertainment", placeholder: "200" },
      { type: "number", name: "savings_goal", label: "Savings Goal (%)", placeholder: "20", min: 0, max: 100 }
    ]
  },
  compound_interest_calculator: {
    name: "Compound Interest Calculator",
    description: "Calculate compound interest on investments",
    icon: "📈",
    color: "bg-blue-600",
    inputs: [
      { type: "number", name: "principal", label: "Principal Amount", placeholder: "10000", required: true },
      { type: "number", name: "rate", label: "Annual Interest Rate (%)", placeholder: "5", min: 0, max: 100 },
      { type: "number", name: "time", label: "Time Period (years)", placeholder: "10", min: 1, max: 100 },
      { type: "select", name: "compound_frequency", label: "Compound Frequency", options: [
        { value: "annually", label: "Annually" },
        { value: "semi-annually", label: "Semi-annually" },
        { value: "quarterly", label: "Quarterly" },
        { value: "monthly", label: "Monthly" },
        { value: "daily", label: "Daily" }
      ] },
      { type: "number", name: "monthly_contribution", label: "Monthly Contribution", placeholder: "500", min: 0 }
    ]
  },
  tax_calculator: {
    name: "Tax Calculator",
    description: "Calculate income tax based on different brackets",
    icon: "🧾",
    color: "bg-red-600",
    inputs: [
      { type: "number", name: "income", label: "Annual Income", placeholder: "75000", required: true },
      { type: "select", name: "filing_status", label: "Filing Status", options: [
        { value: "single", label: "Single" },
        { value: "married_joint", label: "Married Filing Jointly" },
        { value: "married_separate", label: "Married Filing Separately" },
        { value: "head_of_household", label: "Head of Household" }
      ] },
      { type: "select", name: "country", label: "Country", options: [
        { value: "us", label: "United States" },
        { value: "ca", label: "Canada" },
        { value: "uk", label: "United Kingdom" },
        { value: "au", label: "Australia" }
      ] },
      { type: "number", name: "deductions", label: "Total Deductions", placeholder: "12000", min: 0 }
    ]
  },

  // Additional Design Tools
  color_palette_generator_advanced: {
    name: "Advanced Color Palette Generator",
    description: "Generate advanced color palettes with harmony rules",
    icon: "🎨",
    color: "bg-pink-600",
    inputs: [
      { type: "file", name: "file", label: "Upload Image", accept: "image/*" },
      { type: "color", name: "base_color", label: "Base Color" },
      { type: "select", name: "harmony_type", label: "Color Harmony", options: [
        { value: "complementary", label: "Complementary" },
        { value: "triadic", label: "Triadic" },
        { value: "analogous", label: "Analogous" },
        { value: "split_complementary", label: "Split Complementary" },
        { value: "tetradic", label: "Tetradic" }
      ] },
      { type: "number", name: "palette_size", label: "Palette Size", placeholder: "5", min: 3, max: 10 }
    ]
  },

  // Additional Text Tools
  text_case_converter_advanced: {
    name: "Advanced Text Case Converter",
    description: "Convert text between various case formats",
    icon: "📝",
    color: "bg-indigo-600",
    inputs: [
      { type: "textarea", name: "text", label: "Input Text", placeholder: "Enter your text here", required: true },
      { type: "select", name: "case_type", label: "Case Type", options: [
        { value: "uppercase", label: "UPPERCASE" },
        { value: "lowercase", label: "lowercase" },
        { value: "title_case", label: "Title Case" },
        { value: "camel_case", label: "camelCase" },
        { value: "pascal_case", label: "PascalCase" },
        { value: "snake_case", label: "snake_case" },
        { value: "kebab_case", label: "kebab-case" },
        { value: "constant_case", label: "CONSTANT_CASE" }
      ] },
      { type: "checkbox", name: "preserve_spacing", label: "Preserve Original Spacing" }
    ]
  },

  // Additional Productivity Tools
  habit_tracker: {
    name: "Habit Tracker",
    description: "Track daily habits and build consistency",
    icon: "📈",
    color: "bg-green-600",
    inputs: [
      { type: "text", name: "habit_name", label: "Habit Name", placeholder: "Exercise", required: true },
      { type: "select", name: "frequency", label: "Frequency", options: [
        { value: "daily", label: "Daily" },
        { value: "weekly", label: "Weekly" },
        { value: "monthly", label: "Monthly" }
      ] },
      { type: "number", name: "target_days", label: "Target Days", placeholder: "30", min: 1, max: 365 },
      { type: "text", name: "reminder_time", label: "Reminder Time", placeholder: "09:00" },
      { type: "textarea", name: "notes", label: "Notes", placeholder: "Additional notes about this habit" }
    ]
  },
  goal_tracker: {
    name: "Goal Tracker",
    description: "Set and track progress towards goals",
    icon: "🎯",
    color: "bg-purple-600",
    inputs: [
      { type: "text", name: "goal_title", label: "Goal Title", placeholder: "Learn Python Programming", required: true },
      { type: "textarea", name: "goal_description", label: "Goal Description", placeholder: "Master Python programming fundamentals" },
      { type: "select", name: "goal_type", label: "Goal Type", options: [
        { value: "learning", label: "Learning" },
        { value: "fitness", label: "Fitness" },
        { value: "career", label: "Career" },
        { value: "personal", label: "Personal" },
        { value: "financial", label: "Financial" }
      ] },
      { type: "date", name: "target_date", label: "Target Date", required: true },
      { type: "number", name: "progress_percentage", label: "Current Progress (%)", placeholder: "25", min: 0, max: 100 }
    ]
  },

  // Additional Security Tools
  ssl_certificate_checker: {
    name: "SSL Certificate Checker",
    description: "Check SSL certificate validity and security",
    icon: "🛡️",
    color: "bg-green-600",
    inputs: [
      { type: "text", name: "domain", label: "Domain Name", placeholder: "example.com", required: true },
      { type: "number", name: "port", label: "Port", placeholder: "443", min: 1, max: 65535 },
      { type: "checkbox", name: "check_expiry", label: "Check Expiry Date", defaultChecked: true },
      { type: "checkbox", name: "check_chain", label: "Check Certificate Chain", defaultChecked: true },
      { type: "checkbox", name: "check_ocsp", label: "Check OCSP Status", defaultChecked: true }
    ]
  },
  network_security_scanner: {
    name: "Network Security Scanner",
    description: "Scan network for security vulnerabilities",
    icon: "🔍",
    color: "bg-red-600",
    inputs: [
      { type: "text", name: "target", label: "Target IP/Network", placeholder: "192.168.1.0/24", required: true },
      { type: "select", name: "scan_type", label: "Scan Type", options: [
        { value: "quick", label: "Quick Scan" },
        { value: "comprehensive", label: "Comprehensive Scan" },
        { value: "vulnerability", label: "Vulnerability Scan" }
      ] },
      { type: "checkbox", name: "check_ports", label: "Check Open Ports", defaultChecked: true },
      { type: "checkbox", name: "check_services", label: "Check Services", defaultChecked: true },
      { type: "checkbox", name: "check_vulnerabilities", label: "Check Vulnerabilities", defaultChecked: true }
    ]
  },
  data_breach_checker: {
    name: "Data Breach Checker",
    description: "Check if your data has been compromised in breaches",
    icon: "🚨",
    color: "bg-red-600",
    inputs: [
      { type: "email", name: "email", label: "Email Address", placeholder: "user@example.com", required: true },
      { type: "checkbox", name: "check_username", label: "Check Username", defaultChecked: true },
      { type: "checkbox", name: "check_password", label: "Check Password", defaultChecked: true },
      { type: "checkbox", name: "detailed_report", label: "Detailed Report", defaultChecked: true }
    ]
  }
};