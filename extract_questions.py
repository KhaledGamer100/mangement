import re
import json
from pypdf import PdfReader

def clean_text(text):
    # Remove page numbers like "166" at the start/end
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        if line.strip().isdigit():
            continue
        if "بنك أسئلة مادة مبادئ إدارة الأعمال" in line:
            continue
        if "السؤال الأول" in line or "السؤال الثاني" in line:
            continue
        cleaned_lines.append(line)
    return '\n'.join(cleaned_lines)

def extract_mc_questions(pages):
    full_text = ""
    for page in pages:
        full_text += clean_text(page.extract_text()) + "\n"
    
    # Regex to find questions starting with a number
    # This is tricky because the text might be messy.
    # We'll split by number followed by space or dot
    
    # Normalize some text
    full_text = full_text.replace('أ .', 'أ.').replace('ب .', 'ب.').replace('ج .', 'ج.').replace('د .', 'د.')
    
    questions = []
    
    # Regex for question start: Look for "number " at start of line or after newline
    # But wait, Arabic text RTL might make this tricky in raw extraction, 
    # but usually pypdf extracts in logical order (LTR characters, but Arabic words).
    
    # Let's try splitting by regex `\n\d+\s`
    segments = re.split(r'\n(\d+)\s', full_text)
    
    # segments[0] is garbage before first question
    # segments[1] is number 1
    # segments[2] is text for q1
    # segments[3] is number 2
    # segments[4] is text for q2...
    
    for i in range(1, len(segments), 2):
        q_num = segments[i]
        q_body = segments[i+1]
        
        # Now extract options from q_body
        # Options usually marked with أ. ب. ج. د.
        # But sometimes they are messy.
        
        # Simple heuristic: Split by option markers
        # Be careful of order.
        
        options = {}
        
        # Find 'أ.'
        parts_a = re.split(r'\sأ\.\s|\sأ\.', q_body)
        if len(parts_a) > 1:
            question_text = parts_a[0].strip()
            rest = parts_a[1]
            
            # Find 'ب.' inside rest
            parts_b = re.split(r'\sب\.\s|\sب\.', rest)
            if len(parts_b) > 1:
                options['a'] = parts_b[0].strip()
                rest = parts_b[1]
                
                # Find 'ج.'
                parts_c = re.split(r'\sج\.\s|\sج\.', rest)
                if len(parts_c) > 1:
                    options['b'] = parts_c[0].strip()
                    rest = parts_c[1]
                    
                    # Find 'د.'
                    parts_d = re.split(r'\sد\.\s|\sد\.', rest)
                    if len(parts_d) > 1:
                        options['c'] = parts_d[0].strip()
                        options['d'] = parts_d[1].strip()
                    else:
                        options['c'] = rest.strip()
                        options['d'] = "غير موجود" # Sometimes only 3 options?
                else:
                     options['b'] = rest.strip()
            else:
                 options['a'] = rest.strip()
        else:
            # Fallback or malformed
            question_text = q_body.strip()
            options = {"a": "", "b": "", "c": "", "d": ""}

        questions.append({
            "id": f"mc_{q_num}",
            "type": "mc",
            "question": question_text,
            "options": options
        })
        
    return questions

def extract_tf_questions(pages):
    full_text = ""
    for page in pages:
        full_text += clean_text(page.extract_text()) + "\n"
        
    segments = re.split(r'\n(\d+)\s', full_text)
    
    questions = []
    for i in range(1, len(segments), 2):
        q_num = segments[i]
        q_body = segments[i+1]
        
        # Remove "صح (أ) خطأ (ب)" or similar
        cleaned_q = re.sub(r'صح\s*\(\s*أ\s*\)\s*خطأ\s*\(\s*ب\s*\)', '', q_body)
        cleaned_q = re.sub(r'صح\s*\(\s*أ\s*\)', '', cleaned_q)
        cleaned_q = re.sub(r'خطأ\s*\(\s*ب\s*\)', '', cleaned_q)
        
        questions.append({
            "id": f"tf_{q_num}",
            "type": "tf",
            "question": cleaned_q.strip().replace('\n', ' '),
            "options": {"a": "صح", "b": "خطأ"}
        })
        
    return questions

def main():
    path = "/tmp/file_attachments/مبادئ إدارة الاعمال/بنك اسئلة.pdf"
    reader = PdfReader(path)
    
    # Pages 1-10 are indices 1 to 10 (Book pages 166-175)
    # Actually wait, index 0 is page 165 (Cover/Intro)
    # Index 1 is page 166 (Start of MC)
    # Index 10 is page 175 (End of MC?)
    # Let's verify MC range: 1 to 10 inclusive.
    mc_pages = [reader.pages[i] for i in range(1, 11)]
    mc_questions = extract_mc_questions(mc_pages)
    
    # T/F range: 11 to 17
    # Index 11 is page 176 (Start of T/F)
    tf_pages = [reader.pages[i] for i in range(11, 18)]
    tf_questions = extract_tf_questions(tf_pages)
    
    all_data = {
        "mc": mc_questions,
        "tf": tf_questions
    }
    
    with open("extracted_raw.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
        
    print(f"Extracted {len(mc_questions)} MC questions and {len(tf_questions)} T/F questions.")

if __name__ == "__main__":
    main()
