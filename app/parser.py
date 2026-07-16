import re
import hashlib
import pypdf

# Regex to match potential headings like "1. Device Overview" or "2.1.1.1 Battery Life"
HEADING_REGEX = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$")

# Allowed heading titles from the CT-200 manual (including ligatures like fi, ff, fl)
VALID_HEADING_TITLES = {
    "device overview",
    "intended use",
    "indications and contraindications",
    "physical and electrical specifications",
    "physical and electrical speciﬁcations",
    "general specifications",
    "general speciﬁcations",
    "battery life under typical use",
    "cuff specifications",
    "cuﬀ specifications",
    "cuﬀ speciﬁcations",
    "device operation",
    "powering on and profile selection",
    "powering on and proﬁle selection",
    "cuff inflation sequence",
    "cuﬀ inflation sequence",
    "cuﬀ inﬂation sequence",
    "auto shutoff",
    "auto shutoﬀ",
    "result display and classification",
    "result display and classiﬁcation",
    "alarms and safety behavior",
    "overpressure protection",
    "error codes",
    "alarm thresholds",
    "data management",
    "local storage",
    "bluetooth sync",
    "data export",
    "maintenance and cleaning",
    "cleaning instructions",
    "calibration",
    "troubleshooting",
    "inconsistent readings",
    "regulatory information",
    "classification",
    "classiﬁcation"
}

def is_valid_heading(numbering: str, title: str, stack: list[str]) -> bool:
    if title.lower().strip() not in VALID_HEADING_TITLES:
        return False
        
    try:
        parts = [int(p) for p in numbering.split('.')]
    except ValueError:
        return False
    
    if not stack:
        return len(parts) == 1 and parts[0] == 1

    # Check if it is a descendant of the top of the stack (e.g. top is 2.1, parts is 2.1.1.1)
    top_parts = [int(p) for p in stack[-1].split('.')]
    if len(parts) > len(top_parts) and parts[:len(top_parts)] == top_parts:
        return True
        
    # Check if it is a sibling of any active heading in the stack
    for item in stack:
        item_parts = [int(p) for p in item.split('.')]
        if len(parts) == len(item_parts):
            if parts[:-1] == item_parts[:-1] and parts[-1] == item_parts[-1] + 1:
                return True
                
    return False

def parse_pdf_to_nodes(pdf_path: str, version_id: str) -> list[dict]:
    reader = pypdf.PdfReader(pdf_path)
    lines = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            for line in text.splitlines():
                line_str = line.strip()
                if line_str and not line_str.startswith("=== PAGE"):
                    lines.append(line_str)
                    
    parsed_nodes = []
    stack = []
    current_node = None
    
    for line in lines:
        match = HEADING_REGEX.match(line)
        if match:
            numbering, title = match.groups()
            numbering = numbering.rstrip('.')
            active_numbers = [n["numbering"] for n in stack]
            
            if is_valid_heading(numbering, title, active_numbers):
                if current_node:
                    parsed_nodes.append(current_node)
                    
                parts = [int(p) for p in numbering.split('.')]
                level = len(parts)
                
                while stack and stack[-1]["level"] >= level:
                    stack.pop()
                    
                parent_id = stack[-1]["id"] if stack else None
                node_id = f"{version_id}_{numbering}"
                
                parent_path = stack[-1]["heading_path"] if stack else ""
                heading_path = f"{parent_path}/{numbering} {title}"
                
                current_node = {
                    "id": node_id,
                    "version_id": version_id,
                    "heading": f"{numbering} {title}",
                    "level": level,
                    "body_text": "",
                    "parent_id": parent_id,
                    "heading_path": heading_path,
                    "numbering": numbering
                }
                stack.append({
                    "id": node_id,
                    "level": level,
                    "numbering": numbering,
                    "heading_path": heading_path
                })
                continue
                
        if current_node:
            if current_node["body_text"]:
                current_node["body_text"] += "\n" + line
            else:
                current_node["body_text"] = line
                
    if current_node:
        parsed_nodes.append(current_node)
        
    for node in parsed_nodes:
        combined_text = f"{node['heading']}\n{node['body_text']}"
        node["content_hash"] = hashlib.sha256(combined_text.encode("utf-8")).hexdigest()
        node.pop("numbering", None)
        
    return parsed_nodes
