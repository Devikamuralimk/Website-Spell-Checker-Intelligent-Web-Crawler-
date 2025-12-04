from spellchecker import SpellChecker
import google.generativeai as genai

spell = SpellChecker()

def traditional_spell_check(text):
    """Detect misspelled words using pyspellchecker"""
    words = text.split()
    misspelled = spell.unknown(words)
    
    result = []
    for w in misspelled:
        result.append({
            "word": w,
            "suggestion": spell.correction(w)
        })
    return result


def gemini_spell_check(text, api_key):
    """Use Gemini to find spelling mistakes"""
    genai.configure(api_key=api_key)

    prompt = """
    Identify spelling mistakes in the text and return JSON:
    {
      "misspelled": [{"word": "", "suggestion": ""}]
    }
    Text:
    """ + text

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)

    return response.text
