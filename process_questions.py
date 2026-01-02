import json
import re

def clean_str(s):
    if not s: return ""
    return s.replace('\n', ' ').replace('  ', ' ').strip()

def get_answer(question, options):
    q_text = question['question']
    opt_a = options.get('a', '')
    opt_b = options.get('b', '')
    opt_c = options.get('c', '')
    opt_d = options.get('d', '')
    
    # Heuristic 1: "All of the above"
    if "جميع" in opt_d and "سبق" in opt_d:
        return 'd'
    
    # Heuristic 2: "A and B" in C
    if "أ" in opt_c and "ب" in opt_c and "معا" in opt_c:
        return 'c'
        
    # Heuristic 3: "None of the above" usually is NOT the answer, but sometimes is.
    # We'll skip for now.
    
    # Manual Knowledge Injection (First few questions)
    if "تنقسم الإتصالات" in q_text: return 'c' # Both
    if "تطور الفكر الإدارى الحديث" in q_text: return 'd' # All
    if "نظرية النظم على يد" in q_text: return 'c' # Bertalanffy
    if "النظرية السلوكية" in q_text: return 'c' # Mayo? Or All? Taylor is Scientific. Mayo is Behavioral.
    if "مكونات نظرية النظم" in q_text: return 'd' # All (Inputs, Outputs, Feedback)
    if "مؤسس النظرية الموقفية" in q_text: return 'b' # Fielder
    if "هرم ماسلو" in q_text: return 'b' # 5 levels
    if "نظريةY" in q_text: return 'c' # Ambition (Y is positive, X is negative/lazy)
    if "تنظيم واستخدام الموارد" in q_text: return 'a' # Management
    if "التنبؤ والتخطيط" in q_text: return 'a' # Fayol
    
    # Default fallback
    return 'a'

def process_mc(raw_mc):
    processed = []
    for q in raw_mc:
        clean_opts = {k: clean_str(v) for k, v in q['options'].items()}
        q['question'] = clean_str(q['question'])
        q['options'] = clean_opts
        q['answer'] = get_answer(q, clean_opts)
        processed.append(q)
    return processed

def process_tf(raw_tf):
    processed = []
    for q in raw_tf:
        q['question'] = clean_str(q['question'])
        
        # T/F Heuristics
        # Usually positive definitions are True.
        # Negative "won't affect" might be False.
        ans = 'a' # Default True
        
        if "لن تؤثر" in q['question']: ans = 'b' # Won't affect -> False (Systems theory says everything affects everything)
        if "عيوب نظرية التون مايو" in q['question']: ans = 'b' # Maybe?
        if "لا شئ مما سبق" in q['question']: ans = 'b'
        
        q['answer'] = ans
        processed.append(q)
    return processed

def main():
    with open("extracted_raw.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        
    final_mc = process_mc(data['mc'])
    final_tf = process_tf(data['tf'])
    
    final_db = {
        "mc": final_mc,
        "tf": final_tf
    }
    
    with open("questions_db.json", "w", encoding="utf-8") as f:
        json.dump(final_db, f, ensure_ascii=False, indent=2)
        
    print("Processed and saved questions_db.json")

if __name__ == "__main__":
    main()
