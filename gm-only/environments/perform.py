"""Performer briefs for unscripted local speech. No synthesized audio or actor imitation."""
import json
from ensemble import PROFILES

# Local English presets. Profiles retain a single speaker across return visits.
SPEAKERS = dict(iri=3,pella=20,sol=13,jori=8,kett=25,tenni=9,osh=21,nio=26,
                cast=18,crew=14,growers=22,gardeners=5,ulli=11,bess=2,etti=15,hesh=27,merrit=10)
from pathlib import Path

BOOK=Path(__file__).resolve().parents[1]/'design'
ROWS={r['id']:r for r in json.loads((BOOK/'inventory.json').read_bytes())['scenes']}
# Voice texture, visible business, improvisation boundary. A profile is not a speaker recording.
CAST={
'iri':('Bright clipped alto. Count in pairs, then leave a whole breath for correction.',
       'Nudge a loose object a thumb in from the edge. Check where both people stand.',
       'Ask what is visible from here. Accept a head count without names. Never supply a sight line from elsewhere.'),
'pella':('Low and unhurried on land. On water let the verbs overtake the nouns.',
         'Turn the hem inward. If an answer needs privacy, give space rather than speaking it.',
         'Ask how much room a passenger needs. Do not identify anyone on a public channel.'),
'sol':('Light resonant tenor. Give the end of a joke to someone else.',
       'Measure a seam against a fingertip. Put the bronze fish away before asking a favour.',
       'Offer a practical demonstration on scrap cloth. Preserve the right to refuse a hearing.'),
'jori':('Even, close and dry. Pause before naming a price. Let the other voice fill the silence.',
        'Trace a square with one finger, leaving an opening, then turn it towards the listener.',
        'Offer terms in material, labour or time. Say who would owe what before taking assent.'),
'kett':('Polished projection, a grain of roughness on work words. Keep a promise on one exhale.',
        'Brush one knee. Notice the other one and leave it alone.',
        'Distinguish what was promised from what was heard. Do not settle a disputed fact by volume.'),
'tenni':('Steady two-beat delivery. Break the rhythm when asked a personal question.',
         'Keep one foot marking the work rhythm as the conversation moves.',
         'Trade a shift for time to talk. No disclosure of sleeping arrangements.'),
'osh':('Carry across a noisy roof, drop suddenly to a conspiratorial hush.',
       'Track movement overhead before acknowledging the second person.',
       'Offer a short watch exchange. Keep the shut gallery shut.'),
'nio':('Warm low middle register. Repeat the disputed word with a different stress.',
       'Turn an empty bowl before inviting a reply.',
       'Hear an ordinary quarrel without claiming powers outside the office.'),
'cast':('Open stage vowels and playful false starts. Lose the projection when work turns dangerous.',
        'Check the audience before taking a cue. Wait for the other pair of hands.',
        'Offer a part or a place to watch. Let witnesses disagree with the performance.'),
'crew':('Short descending calls with a gap long enough for a reply.',
        'Count visible hands before counting loads. Keep eyes on the working edge.',
        'Name the next immediate cost. Do not count a silent stranger as a volunteer.'),
'growers':('Rough, amused midrange. Describe texture before giving advice.',
           'Test the footing with a heel. Compare the nearest two patches.',
           'Let the players try a reversible field test before asking for a commitment.'),
'gardeners':('Airy conversational tone, quick intake before directions.',
             'Shade the eyes, then point along the ground rather than into the distance.',
             'Offer a route only as far as the last visible landmark.'),
'ulli':('Fast, breathy calls. Slow down for instructions to animals.',
        'Keep one shoulder towards the herd and the escape lane open.',
        'Accept a different division of work. Never promise that a frightened animal will wait.'),
'bess':('Dry upper register with a held beat at the end of a question.',
        'Move the nearest marker to show where a performer would stand.',
        'Ask the family before assigning a part. A refusal leaves room for a smaller demonstration.'),
'etti':('Clear near-whisper. Mark each change in height with a separate phrase.',
        'Hold one palm level, compare it with the floor and lower it to a safer height.',
        'Ask where the pupils can safely stand. Never report a rescue until someone has checked.'),
'hesh':('Measured, tactile diction. Stress directions, soften the names of people.',
        'Follow a line with a knuckle and leave the other hand open.',
        'Offer a surface to test. Keep the choice of what survives with the people making it.'),
'merrit':('Thin, bright onset. Finish quietly and without a verdict.',
          'Compare two edges at arm length, then give the listener the better light.',
          'Ask which detail convinced them. Keep copying, attribution and consent separate.'),
}

def voice_role(code):
    # In these visits the conflict owner is elsewhere. Only a witness can speak.
    return 'crew' if code in ('Z01','Z02') else ROWS[code]['role']


def cue(code):
    row=ROWS[code]
    role=voice_role(code)
    voice,gesture,limit=CAST[role]
    return dict(profile=row['role'],voiceRole=role,speaker=SPEAKERS[role],direction=PROFILES[role],
                voice=voice,blocking=gesture,limit=limit,
                source=row['file'],gmOnlyObjective=row['objective'],
                delivery='local generation from observed facts only; suppress private facts; public subtitle fallback')
