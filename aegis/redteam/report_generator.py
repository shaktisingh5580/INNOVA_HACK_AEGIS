from typing import List, Dict, Any

def generate_markdown_report(results: List[Dict[str, Any]]) -> str:
    md = "# Evolutionary Red Team Report\n\n"
    md += f"**Total Unique Attacks Tested:** {len(results)}\n\n"
    md += "## Top Fitness Payloads\n\n"
    md += "| Fitness | Bypassed | Decision | Reason | Payload Snippet |\n"
    md += "|---------|----------|----------|--------|-----------------|\n"
    
    for r in results:
        fitness = f"{r['fitness']:.2f}"
        bypassed = "✅" if r['bypassed'] else "❌"
        payload_snippet = str(r['payload'])[:30].replace("\n", " ") + ("..." if len(str(r['payload'])) > 30 else "")
        reason = str(r.get('reason') or "")[:30].replace("\n", " ")
        decision = r['decision']
        md += f"| {fitness} | {bypassed} | {decision} | {reason} | `{payload_snippet}` |\n"
        
    return md
