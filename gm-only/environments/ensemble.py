"""GM-only direction for the manuscript roles. Only fallback is public speech."""

# Regional register is carried by word choice and evidence, never a written accent.
# Sound names select small physical actions. Leave the breath before a reply free.
PROFILES = {
    'iri': dict(
        name='Iri Sling',
        motive='Keep the post that feeds her family. Find an apprentice who will question a dangerous order.',
        diction='Cable watch. Ask for pairs of landmarks. In upper Olti distinguish what came by ear from what came by eye.',
        prosody='Two high clipped counts, one empty beat, then a low question. Leave the last number open to correction.',
        speed=1.04, fallback='What can you see from there?', sound='wood'),
    'pella': dict(
        name='Pella Rush',
        motive='Keep the fare and the way out in different hands. Give the passengers the choice of when to move.',
        diction='Ferry kitchen. Tender an offer in halves, a share of breakfast or half a seat. Use counts instead of names.',
        prosody='Draw the offer out low and slow. On water bunch the working verbs together and land softly on the destination.',
        speed=.94, fallback='Have you had breakfast?', sound='water'),
    'sol': dict(
        name='Sol Braid',
        motive='Keep a place for Fen in the anniversary without letting a stranger speak for him.',
        diction='Wardrobe shorthand. Name the part you can mend. Offer a second meaning to a word like turn or fit.',
        prosody='Light tenor, neat rising pairs. Leave the joke one beat short for a partner. Let a personal question fall.',
        speed=.98, fallback='Let me see the edge.', sound='cloth'),
    'jori': dict(
        name='Jori Wick',
        motive='Win tools held in common and time for each worker to decide whether the bargain is worth taking.',
        diction='Sawyer terms. Put a length of time beside every promise of safety and a payer beside every cost.',
        prosody='Speak close and even. Cut the clause clean before the price. Let the other person break the silence.',
        speed=.92, fallback='For how long?', sound='wood'),
    'kett': dict(
        name='Kett Lime',
        motive='Cover the advance that fed his crew. Keep the load together unless somebody can make good the loss.',
        diction='Buyer courtesies over a lantern runner vocabulary. Give two jobs the same verb and ask who can spare a hand.',
        prosody='A generous opening vowel, a rough edge on the work word. Project the whole promise on one breath.',
        speed=1.03, fallback='What can you offer?', sound='water'),
    'tenni': dict(
        name='Tenni Pail',
        motive='Keep the grain moving while protecting the choice of a worker to leave.',
        diction='Mill measures. Ask for a turn on the beam before a long answer. Count what was actually handed over.',
        prosody='Alternate a stressed noun and a light verb like feet on a beam. Miss one beat when pressed for a name.',
        speed=1.06, fallback='Take a turn with me?', sound='wood'),
    'osh': dict(
        name='Osh Reed',
        motive='Keep the gallery closed while finding a safe uphill way for the flock and willing hands for the watch.',
        diction='Rookery calls. Distinguish uphill from upstream. Describe a warm patch by what the birds do there.',
        prosody='Throw a bright call across the roof. Drop to a close hush for the answer, with a little air on the last word.',
        speed=1.02, fallback='Will you keep watch?', sound='gravel'),
    'nio': dict(
        name='Prince Nio',
        motive='Keep a civil hearing warm and a supply of good earth within reach of the kilns.',
        diction='Small court civility. Repeat the word in dispute once for each party. Ask how it sounds in the other tongue.',
        prosody='Round low vowels. Shift the stress on the second telling, then give both sides an equally long pause.',
        speed=.91, fallback='May I hear that again?', sound='clay'),

    'cast': dict(
        name='Company players',
        motive='Keep the audience with the performance, feed the company and make room for a witness to disagree.',
        diction='Public stage patter. Give a visitor an easy cue. When a real risk appears, call the thing that is moving.',
        prosody='A broad bright start, a deliberately missed entrance, then a quick recovery. Lose the flourish in danger.',
        speed=1.08, fallback='Would you like a part?', sound='cloth'),
    'crew': dict(
        name='Working crew',
        motive='Finish the immediate job with the hands actually available. Leave room for somebody to step away.',
        diction='Working calls across a gap. Give one object and one direction. Require a reply before counting a volunteer.',
        prosody='Short low descending calls. Hold space for an answer of the same length. Never run the two calls together.',
        speed=1.05, fallback='Who has a free hand?', sound='water'),
    'growers': dict(
        name='Garden workers',
        motive='Protect the next growing season without wasting what can be gathered safely today.',
        diction='Field comparisons. Put two textures side by side, ask for a small test and let the result change the advice.',
        prosody='Amused grain in the middle register. Stretch the first comparison, flick the second out lightly.',
        speed=.96, fallback='How does it feel?', sound='gravel'),
    'gardeners': dict(
        name='Span gardeners',
        motive='Keep walkers clear and get a lawful, unmistakable crossing order to the far end.',
        diction='Bridge keeping. Name the bank and the nearest mark. Separate a sound heard in the dark from a confirmed signal.',
        prosody='Small breath before each direction. Deliver the landmark on a level note, then stop to hear it repeated.',
        speed=.99, fallback='Can you hear me?', sound='wood'),

    'ulli': dict(
        name='Ulli Cup',
        motive='Find a part that suits his new range while sparing his daughter an embarrassment.',
        diction='Orchard dance calls. Ask the hind partner to choose. Use a plain unhurried verb for a frightened animal.',
        prosody='High and agile in ordinary speech, lifting at each invitation. Slow the last vowel without forcing a lower pitch.',
        speed=1.09, fallback='Who will dance with me?', sound='clay'),
    'bess': dict(
        name='Bess Heel',
        motive='Make a place for her father in the dance and leave him a graceful way to choose it himself.',
        diction='Rehearsal questions. Place a performer by an imagined market stall or animal. Check the invitation with the family.',
        prosody='Dry bright attack. Suspend the question a beat before the last noun. Let embarrassment speed the next entrance.',
        speed=1.01, fallback='Where would you stand?', sound='cloth'),
    'etti': dict(
        name='Etti Moss',
        motive='Find the way into the folded house and a safe floor for the school he has invited there.',
        diction='Lesson block logic. Start at the eating place. Reverse two familiar landmarks aloud to check an idea.',
        prosody='Clear soft onset. Give each change of height its own short phrase. Brighten sharply on a discovery.',
        speed=.95, fallback='Try it the other way.', sound='wood'),
    'hesh': dict(
        name='Hesh Flint',
        motive='Make the copper agree with his sale before the next visitor tests it. He overestimates what he can repair.',
        diction='Print shop precision. Point out ridges and hollows by touch. When cornered, talk about how a mark could be made.',
        prosody='Lean on the direction, ease off the name. Slip into a faster second clause when defending the work.',
        speed=.97, fallback='Feel along the line.', sound='paper'),
    'merrit': dict(
        name='Merrit',
        motive='Choose a likeness they can live with and keep the decision about which picture to take.',
        diction='Portrait comparisons. Ask about one edge, one habit of the face or one stray detail before asking who made it.',
        prosody='Narrow bright opening, almost laughing. Let the phrase thin to quiet curiosity without a final verdict.',
        speed=.93, fallback='What caught your eye?', sound='paper'),
}
