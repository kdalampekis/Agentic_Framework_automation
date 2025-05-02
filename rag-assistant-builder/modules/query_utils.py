from nltk.corpus import wordnet
import nltk

nltk.download('wordnet')

def expand_query_with_synonyms(text: str, max_synonyms_per_word: int = 2) -> str:
    words = text.split()
    expanded = []

    for word in words:
        synonyms = set()
        for syn in wordnet.synsets(word):
            for lemma in syn.lemmas():
                synonyms.add(lemma.name().replace('_', ' '))
                if len(synonyms) >= max_synonyms_per_word:
                    break
            if len(synonyms) >= max_synonyms_per_word:
                break
        expanded.append(word)
        expanded.extend(syn for syn in list(synonyms)[:max_synonyms_per_word] if syn != word)

    return " ".join(expanded)