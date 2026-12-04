"""Tra IPA nhanh từ dòng lệnh.

Ví dụ: python ipa.py schedule "take it for granted"
"""
import sys

from ipa_lookup import lookup_ipa


def main(words):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not words:
        print('Cách dùng: python ipa.py <từ> ["cụm từ"] ...')
        return 1
    for w in words:
        print(f"{w}: {lookup_ipa(w) or '(không tìm thấy IPA)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
