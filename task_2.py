import requests
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt

def get_text(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Reading error {e}")
        return None

def clean_text(text):
    return re.findall(r'\b\w+\b', text.lower())

def map_function(word):
    return word, 1

def shuffle_function(mapped_values):
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()

def reduce_function(key_values):
    key, values = key_values
    return key, sum(values)

def map_reduce(text):
    words = clean_text(text)
    with ThreadPoolExecutor() as executor:
        mapped = list(executor.map(map_function, words))

    shuffled = shuffle_function(mapped)

    with ThreadPoolExecutor() as executor:
        reduced = list(executor.map(reduce_function, shuffled))

    return dict(reduced)

def visualize_top_words(word_counts, top_n=10):
    sorted_words = sorted(word_counts.items(), key=lambda item: item[1], reverse=True)[:top_n]
    words, counts = zip(*sorted_words)

    plt.figure(figsize=(10, 6))
    plt.bar(words, counts, color='skyblue')
    plt.xlabel("Words")
    plt.ylabel("Count")
    plt.title(f"Top words counts")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    url = "ADD URL.txt"  
    text = get_text(url)

    if text:
        word_counts = map_reduce(text)
        visualize_top_words(word_counts, top_n=10)
    else:
        print("Text not found")
