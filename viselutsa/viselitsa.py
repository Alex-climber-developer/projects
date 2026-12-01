"""Консольная игра «Виселица»."""
import random
import re
from pathlib import Path

ALPHABET = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
MAX_ERRORS = 6


def load_words(path=None):
    path = Path(path) if path is not None else Path(__file__).with_name('data.txt')
    words = []
    for number, line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r'\s*\d+\s+([а-яё-]+)\s*', line, re.I)
        if not match:
            raise ValueError(f'Некорректная строка словаря: {number}')
        words.append(match[1].lower())
    if len(words) < 1000:
        raise ValueError('В словаре должно быть не менее 1000 слов')
    return words


def random_word(words, level):
    if not 1 <= level <= 10:
        raise ValueError('Уровень должен быть от 1 до 10')
    return random.choice(words[(level - 1)*100:level*100])


class Game:
    def __init__(self, word):
        self.word = word.lower()
        if not self.word or not any(c in ALPHABET for c in self.word) or any(c not in ALPHABET+'-' for c in self.word):
            raise ValueError('Некорректное слово')
        self.guessed = set()
        self.errors = 0

    @property
    def masked(self):
        return ' '.join(c if c in self.guessed or c == '-' else '_' for c in self.word)

    @property
    def won(self):
        return all(c in self.guessed or c == '-' for c in self.word)

    @property
    def lost(self):
        return self.errors >= MAX_ERRORS

    def guess(self, letter):
        if self.won or self.lost:
            return 'finished'
        letter = letter.strip().lower()
        if len(letter) != 1 or letter not in ALPHABET:
            return 'invalid'
        if letter in self.guessed:
            return 'repeat'
        self.guessed.add(letter)
        if letter in self.word:
            return 'correct'
        self.errors += 1
        return 'wrong'


def draw(errors):
    parts = [c if errors >= i else ' ' for i, c in enumerate('O|/\\/\\', 1)]
    head, body, left, right, leg1, leg2 = parts
    return '\n'.join([' +---+', ' |   |', f' |   {head}', f' |  {left}{body}{right}', f' |  {leg1} {leg2}', '_|_'])


def play(words):
    while True:
        raw = input('Уровень сложности (1–10): ').strip()
        if raw in {str(n) for n in range(1, 11)}:
            break
        print('Введите число от 1 до 10.')
    game = Game(random_word(words, int(raw)))
    messages = {'invalid': 'Введите одну русскую букву.', 'repeat': 'Эта буква уже была.', 'correct': 'Верно!', 'wrong': 'Нет такой буквы.'}
    while not (game.won or game.lost):
        print(draw(game.errors), game.masked, sep='\n')
        print(f'Осталось ошибок: {MAX_ERRORS-game.errors}. Буквы: {", ".join(sorted(game.guessed)) or "—"}')
        print(messages[game.guess(input('Буква: '))])
    print(draw(game.errors), game.masked, sep='\n')
    print(('Победа!' if game.won else 'Поражение.') + f' Слово: {game.word}')


def main():
    try:
        words = load_words()
        print('Виселица — угадайте слово за шесть ошибок.')
        while True:
            play(words)
            while True:
                answer = input('Ещё раз? (да/нет): ').strip().lower()
                if answer in ('да', 'нет'):
                    break
                print('Введите да или нет.')
            if answer == 'нет':
                break
    except (EOFError, KeyboardInterrupt):
        print('\nИгра завершена.')
    except (OSError, ValueError) as exc:
        print(f'Ошибка: {exc}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
