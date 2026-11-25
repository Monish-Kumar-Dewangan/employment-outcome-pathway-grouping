with open(r'C:\Users\monis\.gemini\antigravity\brain\ff5a0160-f418-459a-a102-05c745d74345\scratch\report_text.txt', encoding='utf-8') as f:
    lines = f.readlines()

targets = [
    "4.1 Source and Licence",
    "4.4 Preprocessing",
    "6.3 Demo",
    "7.1 Evaluation Setup",
    "7.2 Results Against the Baseline",
    "7.4 Discussion",
    "8. Limitations and Ethical Considerations",
    "9. Conclusion and Future Work",
    "C.3 Planned robustness checks"
]

for idx, line in enumerate(lines):
    for t in targets:
        if t in line:
            print(f"=== {line.strip()} at line {idx} ===")
            for j in range(idx, min(idx + 5, len(lines))):
                print(f"   {lines[j].strip()[:90]}")
