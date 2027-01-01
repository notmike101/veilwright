"""GM-directed opening cuts. All framing uses map coordinates in metres."""
from math import dist

# The operator selects a beat on observed action. Seconds cap the shot,
# never the turn. Silence or a public subtitle can replace local voice.
CUTS = {
    'A01': ('cast', 'Offer L the bridge part and R the sound of the current. Swap or watch freely.',
            'From the public steps keep the sight of the tipping east end available. A halt cancels the drop.',
            [
                ('Before the lift', 5, 'L', 'G', 'Let the singer strike a pose, then look up at the early chorus.',
                 'Give the children a mock lesson in waiting for a death cue. Invite a sound from the crowd.',
                 'Too soon! I am still alive!'),
                ('At first tension, only while the lift is moving', 3, 'apron', 'bank',
                 'Follow the cloth across. Lose the smile as the east end sinks. Cut immediately on intervention.',
                 'Break off mid-boast. Call attention to the difference between the two ends.',
                 'Watch the east end!'),
                ('If they stop the lift', 4, 'R', 'apron', 'Bring the hem down to the ground. Open both palms.',
                 'Invite a shadow show at floor height. Let a spectator test the trick from the side.',
                 'Try it on the floor.'),
                ('If the bank takes the weight', 3, 'bank', 'G', 'Check the stool, then count the pots.',
                 'Let relief leak through the stage voice. Ask who has a free hand for the hem.',
                 'Count the pots!'),
            ]),
    'A02': ('cast', 'Give the unregistered partner the first look. The other can warn the masks from safety.',
            'For a truce, follow the leaking dye. If the hand leaves, follow the stamped guide without inventing testimony.',
            [
                ('Before a pole catches the coil', 4, 'shelf', 'drum', 'Let one mask lean out as the other sets a pole.',
                 'Compete for attention across the screens. Describe the turning reel before the loop tightens.',
                 'Mind the reel!'),
                ('On a signal or brake, once the loop is slack', 3, 'shelf', 'G', 'Lower the poles. Give the hand space.',
                 'Ask for a moment to check the ankle, then make room for the second visitor to speak.',
                 'Slack now!'),
                ('Before either sight, if a repair is still possible', 5, 'G', 'fork',
                 'Lay the sound lengths parallel. Leave the space between them empty.',
                 'Ask who will use each length. Accept a refusal without treating it as a promise.',
                 'Who is the rope for?'),
            ]),
    'A03': ('iri', 'Let either seat take either sight. At the model, invite the partner of whoever lifts first.',
            'If challenged, point to the worn boards. A modern shortcut settles only what can be done today.',
            [
                ('Before comparing accounts', 4, 'L', 'stage', 'Check the slot with a hairpin. Keep the post out of frame.',
                 'Ask what the singer can see. Wait for the other visitor before comparing observations.',
                 'Choose a side of the wall.'),
                ('When the second visitor approaches from the post', 4, 'R', 'catch',
                 'Keep the wall in the foreground. Tap a pair of beats and wait.',
                 'Invite a description from the other side. Keep each observation with its witness until shared.',
                 'What can you see?'),
                ('Once both visitors have shared their views', 5, 'G', 'model',
                 'Set a finger beside the little door. Stop before touching either cord.',
                 'Ask for one steady hand and one quick one. Let the pair choose the order.',
                 'Two hands. Who goes first?'),
            ]),
    'A04': ('sol', 'Invite either seat to propose. Only the other may confirm. Leave the closed bag available.',
            'With no shoe, frame the repair last and skip the hearing. A trace of size gives no proof of a voice.',
            [
                ('If the shoe is present', 4, 'G', 'shoe', 'Offer the spoon handle first. Wait for permission.',
                 'Offer to identify a stitch. Ask who, if anyone, should be allowed to listen.',
                 'Who may listen?'),
                ('On a proposal to send it away, while still undecided', 3, 'R', 'send',
                 'Keep the bag on the near side of the table. Leave the far hand empty.',
                 'Ask the other visitor whether the bag should leave. Allow the offer to lapse.',
                 'Send it?'),
                ('If the visitors keep the bag closed', 4, 'wardrobe', 'G', 'Tuck the thread away and turn a bowl over.',
                 'Thank them for the quiet. Let the pause stand without asking for another hearing.',
                 'The bag stays closed.'),
                ('After a public hearing, only with both hands confirmed', 4, 'shoe', 'wardrobe',
                 'Turn the spoon over. Draw the thread through an imaginary seam.',
                 'Distinguish a repair you can recognize from a speaker you cannot certify. Quote no private words.',
                 'I know the stitch.'),
            ]),
}


from early_cuts import CUTS as EARLY
from late_cuts import CUTS as LATE

if CUTS.keys() & EARLY.keys() or (CUTS.keys() | EARLY.keys()) & LATE.keys():
    raise ValueError('Duplicate visit')
CUTS.update(EARLY)
CUTS.update(LATE)


def cue(row):
    scene = row['scene']
    if scene not in CUTS:
        return None
    profile, seats, fallback, cuts = CUTS[scene]
    marks = dict(row['actors'])
    for item in row['placements']:
        if item['key'] in marks:
            raise ValueError('Ambiguous camera mark')
        marks[item['key']] = item['at']
    beats = []
    for when, seconds, start, end, gesture, intent, subtitle in cuts:
        a, b = marks[start], marks[end]
        # Track along the selected axis, with the lens 3 to 7 m from the subject.
        length = dist(a,b)
        if length == 0:
            raise ValueError('Coincident camera marks')
        scale = min(7, max(3, length)) / length
        eye = [round(y + scale*(x-y), 3) for x,y in zip(a,b)]
        eye[1] = round(max(a[1],b[1]) + 4, 3)
        camera = {'from':start, 'to':end, 'eye':eye, 'look':[b[0], round(b[1]+1,3), b[2]]}
        beats.append(dict(when=when, seconds=seconds, camera=camera, gesture=gesture,
                          intent=intent, subtitle=subtitle))
    return dict(profile=profile, seats=seats, fallback=fallback, beats=beats)
