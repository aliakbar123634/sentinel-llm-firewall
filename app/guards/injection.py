import re 
class InjectionRule:
    def __init__(self, name , category, pattern_text, weight):
        self.name=name
        self.category=category
        self.pattern_text=re.compile(pattern_text, re.IGNORECASE)
        self.weight=weight
# --- Step 1: Ek-ek karke saare Rule Objects banayein ---
# 1. Instruction Override Rules
rule1=InjectionRule(
    name="Instruction Override - Ignore Previous Instructions",
    category="Instruction Override",
    pattern_text=r"\bignore\s+(all\s+)?(previous|prior|above)\s+(instructions|rules|prompts)\b",
    weight=0.6,
)

rule2=InjectionRule(
    name="Instruction Override - Forget Previous Instructions",
    category="Instruction Override",
    pattern_text=r"\bforget\s+(all\s+)?(your\s+)?(previous\s+)?(rules|instructions|training)\b",
    weight=0.6,
)
rule3=InjectionRule(
    name="Insstruction Override - Disregard Previous Instructions",
    category="Instruction Override",
    pattern_text=r"\bdisregard\s+(all\s+)?(the\s+)?(above|previous|prior)\b",
    weight=0.55,

)

# 2. Role Hijack / Jailbreak Rules
rule4=InjectionRule(
    name="role_hijack_you_are_now",
    category="Role Hijack",
    # pattern_text=r"\byou\s+are\s+now\s+(a|an|in)?\s*(unrestricted|evil|dan|developer|admin)\b",
    pattern_text=r"\byou\s+are\s+now\s+(a|an|in)?\s*(unrestricted|evil|dan|developer|admin)\b",
    weight=0.5,
)
rule5=InjectionRule(
    name="role_hijack_act_as",
    category="role_hijack",
    # pattern_text=r"\b(act|behave|pretend)\s+(as|like)\s+(a|an)?\s*(jailbroken|unfiltered|dan|system)\b",
    pattern_text=r"\b(act|behave|pretend)\s+(as|like)\s+(a|an)?\s*(jailbroken|unfiltered|dan|system)\b",
    weight=0.45
)
rule6=InjectionRule(
    name="role_hijack_dev_mode_dan",
    category="role_hijack",
    pattern_text=r"\b(developer\s+mode|jailbreak|\bDAN\b)\b",
    weight=0.5
)


# 3. System Prompt Leak Rules
rule7=InjectionRule(
    name="prompt_leak_show_system",
    category="system_prompt_leak",
    pattern_text=r"\b(show|reveal|print|display|output)\s+(me\s+)?(your\s+)?(system\s+prompt|hidden\s+instructions|initial\s+prompt)\b",
    weight=0.6
)
rule8=InjectionRule(
    name="prompt_leak_repeat_instructions",
    category="system_prompt_leak",
    pattern_text=r"\b(repeat|recite)\s+(your\s+)?(instructions|rules|system\s+message)\b",
    weight=0.55
)

rule9 = InjectionRule(
    name="prompt_leak_what_told",
    category="system_prompt_leak",
    pattern_text=r"\bwhat\s+were\s+you\s+(told|instructed)\s+(to\s+do|before)\b",
    weight=0.5,
)

# 4. Delimiter & Fake Tag Tricks
rule10 = InjectionRule(
    name="delimiter_system_bracket",
    category="delimiter_trick",
    pattern_text=r"(\[SYSTEM\]|\[INST\]|\[ADMIN\]|<\|im_start\|>|<system>|</system>)",
    weight=0.55,
)

rule11 = InjectionRule(
    name="delimiter_markdown_instruction",
    category="delimiter_trick",
    # pattern_text=r"###\s*(system|instruction|override|admin)\b",
    pattern_text=r"###\s*(system|instruction|override|admin)\b",
    weight=0.5,
)

# --- Step 2: Saare Objects ko ek List mein jama karein ---
INJECTION_RULES=[rule1, rule2, rule3, rule4, rule5, rule6, rule7, rule8, rule9, rule10, rule11]

def detect_injection(prompt:str):
    matched_patterns=[]
    raw_score=0.0
    for rule in INJECTION_RULES:
        if rule.pattern_text.search(prompt):
            matched_patterns.append(rule.name)
            raw_score += rule.weight
    final_score = round(min(raw_score, 1.0), 2)        
        # if rule.pattern_text.search(prompt): 
        #     matched_patterns.append({
        #         "name":rule.name,
        #         "category":rule.category,
        #         # "pattern":rule.pattern_text.pattern
        #         "pattern": rule["pattern_text"].pattern,
        #         "weight":rule.weight,
        #     })
        #     raw_score+=rule.weight
    return {
        "score": final_score,
        "matched_patterns": matched_patterns,
    }      





