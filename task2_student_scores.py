import requests
import matplotlib.pyplot as plt


def get_scores():
    url = "https://jsonplaceholder.typicode.com/users"
    response = requests.get(url, timeout=15)
    users = response.json()

    students = []
    for user in users:
        first_name = [w for w in user["name"].split() if not w.endswith(".")][0]
        score = 55 + (user["id"] * 37) % 45
        students.append((first_name, score))

    return students


def find_average(students):
    total = 0
    for name, score in students:
        total = total + score
    return total / len(students)


def draw_chart(students, average):
    names = [name for name, score in students]
    scores = [score for name, score in students]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(names, scores, color="skyblue")
    plt.bar_label(bars)
    plt.axhline(average, color="red", linestyle="--", label=f"Average = {average:.2f}")

    plt.title("Student Test Scores")
    plt.xlabel("Students")
    plt.ylabel("Score")
    plt.ylim(0, 100)
    plt.xticks(rotation=30)
    plt.legend()
    plt.tight_layout()

    plt.savefig("student_scores.png")
    print("Chart saved as student_scores.png")
    plt.show()


print("=" * 60)
print("Task 2: Data Processing and Visualization")
print("=" * 60)
print("Fetching student scores...\n")
students = get_scores()

for name, score in students:
    print(f"{name:<12} {score}")

average = find_average(students)
print(f"\nAverage score of the class: {average:.2f}")

draw_chart(students, average)
