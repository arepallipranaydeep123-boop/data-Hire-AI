from langchain_core.prompts import ChatPromptTemplate

from config import get_llm


def generate_interview_questions(topic, difficulty, number_of_questions):
    if not 1 <= number_of_questions <= 10:
        raise ValueError("Number of questions must be between 1 and 10.")

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(
        """
        You are helping a human interviewer prepare for a Data Analyst
        interview. Generate {number} questions.

        Topic: {topic}
        Difficulty: {difficulty}

        For every question, provide a concise answer and a clear explanation.
        Include practical or scenario-based questions where appropriate.
        Do not assess any real candidate or make hiring recommendations.
        Use a numbered list with separate Question, Answer, and Explanation
        labels for each item.
        """
    )
    result = (prompt | llm).invoke({
        "number": number_of_questions,
        "topic": topic,
        "difficulty": difficulty,
    })
    return result.content.strip()
