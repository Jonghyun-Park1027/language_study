BACKGROUND_COLOR = "#B1DDC6"

import random
from tkinter import *
import pandas as pd
from googletrans import Translator
from japanese_mapping import HIRAGANA_TO_KOREAN, KATAKANA_TO_KOREAN

# 번역기 초기화
translator = Translator()

# 번역 캐시 (같은 단어 재번역 방지)
translation_cache = {}

# 현재 카드가 원본인지 번역인지 추적
is_showing_original = True

def is_japanese(text):
    """텍스트가 일본어(히라가나/가타카나)인지 확인"""
    for char in text:
        if '\u3040' <= char <= '\u309F':  # 히라가나
            return True
        if '\u30A0' <= char <= '\u30FF':  # 가타카나
            return True
    return False

def japanese_to_korean(text):
    """일본어(히라가나/가타카나)를 한국어 발음으로 변환"""
    result = []
    i = 0
    while i < len(text):
        # 2글자 요음 먼저 확인
        if i + 1 < len(text):
            two_char = text[i:i+2]
            if two_char in HIRAGANA_TO_KOREAN:
                result.append(HIRAGANA_TO_KOREAN[two_char])
                i += 2
                continue
            if two_char in KATAKANA_TO_KOREAN:
                result.append(KATAKANA_TO_KOREAN[two_char])
                i += 2
                continue

        # 1글자 확인
        char = text[i]
        if char in HIRAGANA_TO_KOREAN:
            result.append(HIRAGANA_TO_KOREAN[char])
        elif char in KATAKANA_TO_KOREAN:
            result.append(KATAKANA_TO_KOREAN[char])
        else:
            result.append(char)  # 매핑 없으면 원본 유지
        i += 1

    return ''.join(result)

def translate_word(word):
    """단어를 한국어로 번역 (자동 언어 감지)"""
    if word in translation_cache:
        return translation_cache[word]

    try:
        # 일본어(히라가나/가타카나)인 경우 직접 변환
        if is_japanese(word):
            korean = japanese_to_korean(word)
        else:
            # 그 외 언어는 Google 번역 사용
            translation = translator.translate(word, src='auto', dest='ko')
            korean = translation.text

        translation_cache[word] = korean
        return korean
    except Exception as e:
        print(f"번역 오류: {e}")
        return "[번역 실패]"

# 단어 로드 (영어 + 일본어 통합)
def load_all_words():
    """모든 단어 파일에서 단어 로드"""
    all_words = []

    # 학습 진행 파일이 있으면 그것을 사용
    try:
        data = pd.read_csv("data/words_to_learn.csv", header=None, names=['word'])
        return data['word'].tolist()
    except FileNotFoundError:
        pass

    # 없으면 원본 파일들에서 로드
    source_files = [
        "data/english_words.csv",
        "data/japanese_words.csv",
    ]

    for file in source_files:
        try:
            data = pd.read_csv(file, header=None, names=['word'])
            all_words.extend(data['word'].tolist())
        except FileNotFoundError:
            print(f"파일을 찾을 수 없습니다: {file}")

    # 학습 진행 파일 생성
    if all_words:
        pd.DataFrame(all_words, columns=['word']).to_csv(
            "data/words_to_learn.csv", index=False, header=False
        )

    return all_words

to_learn = load_all_words()
random.shuffle(to_learn)
current_card = {}
num = 0

def adjust_text_size(text, is_korean=False):
    """텍스트 길이에 따라 폰트 크기와 줄바꿈 조정"""
    text_length = len(text)

    if is_korean:
        if text_length > 20:
            font_size = 35
        elif text_length > 12:
            font_size = 45
        else:
            font_size = 60

        if text_length > 12:
            parts = text.split(',')
            if len(parts) > 1:
                formatted_text = ',\n'.join(parts)
            else:
                words = text.split()
                if len(words) > 1:
                    lines = []
                    current_line = []
                    for word in words:
                        current_line.append(word)
                        if len(' '.join(current_line)) > 15:
                            if len(current_line) > 1:
                                current_line.pop()
                                lines.append(' '.join(current_line))
                                current_line = [word]
                            else:
                                lines.append(word)
                                current_line = []
                    if current_line:
                        lines.append(' '.join(current_line))
                    formatted_text = '\n'.join(lines)
                else:
                    formatted_text = text
        else:
            formatted_text = text
    else:
        if text_length > 30:
            font_size = 35
        elif text_length > 20:
            font_size = 45
        else:
            font_size = 60

        if text_length > 20:
            words = text.split()
            lines = []
            current_line = []

            for word in words:
                current_line.append(word)
                if len(' '.join(current_line)) > 25:
                    if len(current_line) > 1:
                        current_line.pop()
                        lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        lines.append(word)
                        current_line = []

            if current_line:
                lines.append(' '.join(current_line))

            formatted_text = '\n'.join(lines)
        else:
            formatted_text = text

    return formatted_text, font_size

def get_card_title(word):
    """단어 타입에 따른 카드 제목 반환"""
    if is_japanese(word):
        return "日本語"
    return "English"

def show_original():
    """원본 단어 표시"""
    global is_showing_original
    is_showing_original = True
    canvas.itemconfigure(canvas_image, image=card_front_img)
    title = get_card_title(current_card["Original"])
    canvas.itemconfigure(card_title, text=title, fill="black")
    formatted_text, font_size = adjust_text_size(current_card["Original"])
    canvas.itemconfigure(card_word, text=formatted_text, fill="black", font=["Ariel", font_size, "bold"])

def show_translation():
    """번역 표시"""
    global is_showing_original
    is_showing_original = False
    canvas.itemconfigure(canvas_image, image=card_back_img)
    # 일본어면 "한국어 발음", 영어면 "Korean"
    if is_japanese(current_card["Original"]):
        title = "한국어 발음"
    else:
        title = "Korean"
    canvas.itemconfigure(card_title, text=title, fill="white")
    formatted_text, font_size = adjust_text_size(current_card["Translation"], is_korean=True)
    canvas.itemconfigure(card_word, text=formatted_text, fill="white", font=["Ariel", font_size, "bold"])

def flip_card():
    """카드 뒤집기 토글"""
    if not current_card:
        return
    if is_showing_original:
        show_translation()
    else:
        show_original()

def next_card():
    """다음 단어로 이동"""
    global current_card, num, is_showing_original
    num += 1
    if num < len(to_learn):
        word = to_learn[num]
        current_card = {"Original": word, "Translation": translate_word(word)}
        is_showing_original = True
        show_original()
    else:
        canvas.itemconfigure(canvas_image, image=card_front_img)
        canvas.itemconfigure(card_title, text="완료!", fill="black")
        canvas.itemconfigure(card_word, text="모든 단어를\n학습했습니다!", fill="black", font=["Ariel", 40, "bold"])

def mark_known():
    """단어를 알고 있다고 표시하고 목록에서 제거"""
    global current_card, num
    try:
        to_learn.remove(current_card["Original"])
        next_to_learn = pd.DataFrame(to_learn, columns=['word'])
        next_to_learn.to_csv("data/words_to_learn.csv", index=False, header=False)
        if num > 0:
            num -= 1
    except (ValueError, KeyError):
        pass
    next_card()

def first_card():
    """첫 번째 카드 표시"""
    global current_card, num, is_showing_original
    if len(to_learn) > 0:
        word = to_learn[0]
        current_card = {"Original": word, "Translation": translate_word(word)}
        is_showing_original = True
        show_original()


window = Tk()
window.title("Flashy - 단어 학습")
window.config(padx=50, pady=50, bg=BACKGROUND_COLOR)

canvas = Canvas(width=800, height=526, highlightthickness=0, bg=BACKGROUND_COLOR)
card_front_img = PhotoImage(file="./images/card_front.png")
card_back_img = PhotoImage(file="./images/card_back.png")
right_img = PhotoImage(file="./images/right.png")
wrong_img = PhotoImage(file="./images/wrong.png")
flip_img = PhotoImage(file="./images/flip.png")
next_img = PhotoImage(file="./images/next.png")

canvas_image = canvas.create_image(400, 263, image=card_front_img)
card_title = canvas.create_text(400, 150, text="Title", font=["Ariel", 40, "italic"])
card_word = canvas.create_text(400, 285, text="Word", font=["Ariel", 60, "bold"], width=700)

canvas.grid(row=0, column=0, columnspan=4)

# 버튼들: X(다음) | 뒤집기 | 다음 | O(알고있음)
wrong_button = Button(image=wrong_img, highlightthickness=0, command=next_card)
wrong_button.grid(row=1, column=0)

flip_button = Button(image=flip_img, highlightthickness=0, command=flip_card)
flip_button.grid(row=1, column=1)

next_button = Button(image=next_img, highlightthickness=0, command=next_card)
next_button.grid(row=1, column=2)

right_button = Button(image=right_img, highlightthickness=0, command=mark_known)
right_button.grid(row=1, column=3)

# 첫 카드 표시
window.after(100, first_card)

window.mainloop()
