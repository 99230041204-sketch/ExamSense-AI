import json

with open("data/previous_questions/final_question_bank.json", encoding="utf-8") as f:
    questions = json.load(f)

print(f"Total questions: {len(questions)}")
print("\nSample entry structure:")
print(json.dumps(questions[0], indent=2, ensure_ascii=False))