import csv

import final_assistant


test_data = [
    {
        "question": "How many hospitals are in Maharashtra?",
        "expected_keywords": ["maharashtra", "hospital", "beds"],
    },
    {
        "question": "What is the AQI in Amravati?",
        "expected_keywords": ["amravati", "aqi"],
    },
    {
        "question": "What is the traffic congestion in Indiranagar?",
        "expected_keywords": ["indiranagar", "traffic", "congestion"],
    },
    {
        "question": "What is the ICT status of Mumbai?",
        "expected_keywords": ["mumbai", "internet", "4g"],
    },
    {
        "question": "Tell me hospital information for Gujarat",
        "expected_keywords": ["gujarat", "hospital", "beds"],
    },
    {
        "question": "Show AQI for Delhi",
        "expected_keywords": ["delhi", "aqi"],
    },
    {
        "question": "Traffic details of Koramangala",
        "expected_keywords": ["koramangala", "traffic"],
    },
    {
        "question": "Internet access in Pune",
        "expected_keywords": ["pune", "internet"],
    },
    {
        "question": "What is a smart city?",
        "expected_keywords": ["technology", "infrastructure", "services"],
    },
    {
        "question": "Give two benefits of public transport in smart cities.",
        "expected_keywords": ["traffic", "pollution"],
    },
]


def is_correct(answer, expected_keywords):
    answer_lower = answer.lower()
    return all(keyword.lower() in answer_lower for keyword in expected_keywords)


def main():
    correct = 0
    total = len(test_data)
    results = []

    print("===== LLM ACCURACY TEST =====\n")

    for index, item in enumerate(test_data, start=1):
        question = item["question"]
        expected_keywords = item["expected_keywords"]

        try:
            answer, source = final_assistant.answer_question(
                question,
                final_assistant.datasets,
                final_assistant.collection,
            )
            result = "Correct" if is_correct(answer, expected_keywords) else "Wrong"
        except Exception as error:
            answer = f"Error: {error}"
            source = "error"
            result = "Wrong"

        if result == "Correct":
            correct += 1

        print(f"Test {index}")
        print("Question :", question)
        print("Source   :", source)
        print("Expected :", ", ".join(expected_keywords))
        print("Result   :", result)
        print("Answer   :", answer[:300].replace("\n", " "))
        print("-" * 70)

        results.append(
            {
                "question": question,
                "expected_keywords": ", ".join(expected_keywords),
                "source": source,
                "result": result,
                "answer": answer,
            }
        )

    accuracy = (correct / total) * 100

    print("\n===== FINAL RESULT =====")
    print(f"Correct Answers : {correct}")
    print(f"Total Questions : {total}")
    print(f"Accuracy        : {accuracy:.2f}%")

    with open("llm_accuracy_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["question", "expected_keywords", "source", "result", "answer"],
        )
        writer.writeheader()
        writer.writerows(results)

    print("\nResults saved in llm_accuracy_results.csv")


if __name__ == "__main__":
    main()
