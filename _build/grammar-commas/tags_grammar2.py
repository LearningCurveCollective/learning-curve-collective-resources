"""Skill and mistake tags for SAT Grammar 2: Sentence Boundaries, read by grammar_tags.py.

SAT Grammar 2 has no builder: the page itself is the source (it is also the shell the Grammar kit builds on), so this
file names the page and grammar_tags.py reads its lesson questions, its sentence-or-fragment drill and its practice
questions from it. The page does not change.
Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
wrong choice a mistake tag (an id of the shared mistake list, mistakes.json). The rules are in the tagging guide
(https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7). Tagged by Opus 5.5 (high effort) on 2026-12-26. Not tagged: the
twin drill (pick the choices that build the same fence), which has no single right answer.
"""
PAGE = '../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html'
TITLE = 'SAT Grammar 2: Sentence Boundaries'
TAG_SOURCE = 'sat-grammar-sentence-boundaries'
TAG_DIFFICULTY = {
    'medium': 'L11 L12 L17 L18 L19 L20 L21 L22 L23 L24 L25 L26 L27 L28 L29 L30 L31',
    'hard': 'P12 P13 P14 P23 P24',
}
SPL, RUN, FRAG, EXJ = 'boundary.comma-splice', 'boundary.run-on', 'boundary.fragment', 'boundary.extra-joining-word'
FBC, COL, TRW, OPN = 'boundary.fanboys-without-comma', 'boundary.colon-or-dash', 'boundary.comma-with-transition', 'boundary.opener-comma-missing'
_FRAG_OK = (FRAG, 'Called a group of words with no full subject and verb of its own a sentence.')
_SENT_NO = ('boundary', 'Called a full sentence a fragment.')
_TWIN = ('boundary', 'A full stop: correct on its own here, but it is one of three twins (period, semicolon, comma + and), so none of them can be the single answer.')
_NOJOIN = ('boundary', 'Comma before and with no new subject after it.')


def _sort(skill, is_sentence):
    return (skill, _SENT_NO if is_sentence else _FRAG_OK)


TAGS = {
    'L1': _sort('boundary-pronoun-start-still-sentence', True),
    'L2': _sort('fragment-dependent-word', False),
    'L3': _sort('fragment-subject-needs-own-verb', False),
    'L4': _sort('boundary-pronoun-start-still-sentence', True),
    'L5': _sort('fragment-dependent-word', False),
    'L6': _sort('fragment-ing-is-not-a-verb', False),
    'L7': _sort('boundary-transition-start-still-sentence', True),
    'L8': _sort('fragment-dependent-word', False),
    'L9': _sort('boundary-full-sentence-test', True),
    'L10': _sort('fragment-subject-needs-own-verb', False),
    'L11': ('fragment-dependent-word', {'A': _TWIN, 'B': _TWIN, 'C': _TWIN}),
    'L12': ('fragment-dependent-word', {'A': _TWIN, 'B': _TWIN, 'D': _TWIN}),
    'L13': ('boundary-read-both-sides', {'B': ('boundary', 'Labeled the full sentence after the blank a fragment.'),
            'C': ('boundary', 'Labeled the full sentence before the blank a fragment.')}),
    'L14': ('boundary-read-both-sides', {'A': ('boundary', 'Labeled the -ing phrase after the blank a sentence.', 'gap:fragment-ing-is-not-a-verb'),
            'C': ('boundary', 'Got both sides the wrong way round.')}),
    'L15': ('boundary-read-both-sides', {'A': ('boundary', 'Labeled the because part a sentence.', 'gap:fragment-dependent-word'),
            'B': ('boundary', 'Got both sides the wrong way round.')}),
    'L16': ('boundary-read-both-sides', {'A': ('boundary', 'Labeled the phrase after the blank a sentence. It has no verb.'),
            'C': ('boundary', 'Got both sides the wrong way round.')}),
    'L17': ('semicolon-before-transition', {'A': TRW, 'B': (RUN, 'Nothing but however stands between the two sentences.'), 'C': TRW}),
    'L18': ('period-two-sentences', {'A': EXJ, 'C': RUN, 'D': SPL}),
    'L19': ('boundary-comma-fanboys', {'B': SPL, 'C': RUN, 'D': EXJ}),
    'L20': ('semicolon-two-sentences', {'A': EXJ, 'B': SPL, 'C': RUN}),
    'L21': ('extra-info-at-end', {'A': FRAG, 'C': ('boundary', 'No comma before the phrase that comments on the whole sentence.'), 'D': FRAG}),
    'L22': ('boundary-fanboys-no-new-subject', {'A': _NOJOIN, 'B': SPL, 'D': (EXJ, 'A semicolon before and, with no new subject after it.')}),
    'L23': ('colon-not-after-such-as', {'A': FRAG, 'C': (COL, 'A colon right before such as.'), 'D': FRAG}),
    'L24': ('no-comma-clause-second', {'B': SPL, 'C': EXJ, 'D': (EXJ, 'And right after a period.')}),
    'L25': ('fragment-dependent-word', {'B': FRAG, 'C': ('boundary', 'No comma before many of which.'), 'D': (SPL, 'Many of them is a full sentence, so the comma joins two sentences.')}),
    'L26': ('fragment-dependent-word', {'A': FRAG, 'B': FRAG, 'D': SPL}),
    'L27': ('extra-info-at-end', {'B': FRAG, 'C': (SPL, 'This has not happened since is a full sentence.'), 'D': FRAG}),
    'L28': ('boundary-double-conjunction', {'A': (EXJ, 'Although and but in one sentence.'), 'B': FRAG, 'D': OPN}),
    'L29': ('intro-comma-clause-first', {'A': OPN, 'B': FRAG, 'D': (EXJ, 'Because and and in one sentence.')}),
    'L30': ('intro-comma-opening-phrase', {'B': (EXJ, 'But tries to join an opening phrase as if it were a sentence.'), 'C': FRAG, 'D': FRAG}),
    'L31': ('intro-comma-clause-first', {'B': OPN, 'C': FRAG, 'D': FRAG}),
    'sp1': _sort('boundary-full-sentence-test', True),
    'sp2': _sort('fragment-dependent-word', False),
    'sp3': _sort('boundary-pronoun-start-still-sentence', True),
    'sp4': _sort('fragment-ing-is-not-a-verb', False),
    'sp5': _sort('fragment-dependent-word', False),
    'sp6': _sort('boundary-full-sentence-test', True),
    'sp7': _sort('fragment-subject-needs-own-verb', False),
    'sp8': _sort('boundary-pronoun-start-still-sentence', True),
    'sp9': _sort('fragment-dependent-word', False),
    'sp10': _sort('boundary-transition-start-still-sentence', True),
    'sp11': _sort('fragment-ing-is-not-a-verb', False),
    'sp12': _sort('boundary-transition-start-still-sentence', True),
    'sp13': _sort('fragment-dependent-word', False),
    'sp14': _sort('boundary-full-sentence-test', True),
    'sp15': _sort('boundary-full-sentence-test', False),
    'sp16': _sort('boundary-full-sentence-test', True),
    'sp17': _sort('boundary-full-sentence-test', False),
    'sp18': _sort('boundary-full-sentence-test', True),
    'sp19': _sort('fragment-subject-needs-own-verb', False),
    'sp20': _sort('boundary-transition-start-still-sentence', True),
    'sp21': _sort('boundary-full-sentence-test', False),
    'sp22': _sort('boundary-pronoun-start-still-sentence', True),
    'sp23': _sort('fragment-dependent-word', False),
    'sp24': _sort('boundary-full-sentence-test', True),
    'sp25': _sort('fragment-dependent-word', False),
    'sp26': _sort('boundary-full-sentence-test', True),
    'sp27': _sort('fragment-subject-needs-own-verb', False),
    'sp28': _sort('boundary-pronoun-start-still-sentence', True),
    'sp29': _sort('fragment-ing-is-not-a-verb', False),
    'sp30': _sort('boundary-full-sentence-test', True),
    'P1': ('fragment-dependent-word', {'B': FRAG, 'C': (EXJ, 'And and since in one place.'), 'D': FRAG}),
    'P2': ('period-two-sentences', {'A': EXJ, 'B': RUN, 'D': (SPL, 'Today belongs to the second sentence, so the comma joins two sentences.')}),
    'P3': ('no-comma-clause-second', {'A': FRAG, 'B': FRAG, 'C': SPL}),
    'P4': ('semicolon-two-sentences', {'A': RUN, 'C': EXJ, 'D': SPL}),
    'P5': ('boundary-comma-fanboys', {'B': EXJ, 'C': SPL, 'D': FBC}),
    'P6': ('intro-comma-clause-first', {'A': FRAG, 'C': FRAG, 'D': (EXJ, 'Because and so in one sentence.')}),
    'P7': ('colon-list-or-explanation', {'A': RUN, 'B': SPL, 'D': EXJ}),
    'P8': ('colon-not-after-such-as', {'A': FRAG, 'B': FRAG, 'D': (COL, 'A colon right before including.')}),
    'P9': ('boundary-fanboys-no-new-subject', {'B': (EXJ, 'A semicolon before and, with no new subject after it.'), 'C': _NOJOIN, 'D': FRAG}),
    'P10': ('period-two-sentences', {'A': EXJ, 'B': SPL, 'C': RUN}),
    'P11': ('fragment-dependent-word', {'A': FRAG, 'B': FRAG, 'C': ('boundary', 'No comma before which.')}),
    'P12': ('fragment-subject-needs-own-verb', {'A': ('form.no-real-verb', 'Being is not a real verb, so the tower still has no verb.'), 'B': FRAG, 'D': FRAG}),
    'P13': ('period-two-sentences', {'A': ('boundary.transition-with-other-sentence', 'The when part is joined to the first sentence.'),
            'B': ('unclassified', 'A semicolon also joins these two full sentences; the page keys the period. Flagged for review.'),
            'D': ('boundary.transition-with-other-sentence', 'The when part is joined to the first sentence with a comma.')}),
    'P14': ('boundary-double-conjunction', {'A': (EXJ, 'Although and but in one sentence.'), 'C': FRAG, 'D': OPN}),
    'P15': ('fragment-dependent-word', {'A': (EXJ, 'And and when in one place.'), 'C': FRAG, 'D': FRAG}),
    'P16': ('semicolon-before-transition', {'A': (RUN, 'Nothing but however stands between the two sentences.'), 'B': TRW, 'C': TRW}),
    'P17': ('colon-list-or-explanation', {'B': ('boundary', 'No mark before the list that spells out the three kinds.'), 'C': FRAG, 'D': FRAG}),
    'P18': ('intro-comma-opening-phrase', {'B': FRAG, 'C': FRAG, 'D': (EXJ, 'And tries to join an opening phrase as if it were a sentence.')}),
    'P19': ('intro-comma-opening-phrase', {'A': FRAG, 'B': FRAG, 'D': (EXJ, 'And tries to join an opening phrase as if it were a sentence.')}),
    'P20': ('colon-list-or-explanation', {'A': EXJ, 'B': SPL, 'C': RUN}),
    'P21': ('boundary-comma-fanboys', {'B': SPL, 'C': RUN, 'D': EXJ}),
    'P22': ('semicolon-two-sentences', {'A': RUN, 'C': EXJ, 'D': SPL}),
    'P23': ('extra-info-at-end', {'B': FRAG, 'C': ('boundary', 'No comma before the phrase that renames the event.'), 'D': FRAG}),
    'P24': ('fragment-dependent-word', {'A': FRAG, 'B': ('boundary', 'No comma before most of which.'), 'C': FRAG}),
}
