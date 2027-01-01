"""GM only. A05-A08 paired decisions for the opening goal's two registered members."""
from goals import Use


STATIONS = {
    "A05": {
        "a05_cake": ("Seven wakes and a cake", 3, 3),
        "a05_beam": ("Work an hour for eight", 6, 3),
        "a05_orders": ("Carry orders for a pot", 9, 3),
        "a05_edge": ("Count the unhooked tab", 11, 8),
        "a05_turn": ("Turn the meal board", 13, 10),
        "a05_lids": ("Follow the lid mark", 12, 14),
    },
    "A06": {
        "a06_cover": ("Borrow the parasol", 3, 4),
        "a06_lid": ("Set down the lid", 8, 5),
        "a06_decoy": ("Lead the clerk uphill", 4, 7),
        "a06_wait": ("Promise to wait", 9, 10),
        "a06_join": ("Give a second promise", 12, 10),
        "a06_decline": ("Stay on public ground", 6, 14),
    },
    "A07": {
        "a07_strain": ("Take the strain", 3, 6),
        "a07_apron": ("Pad the rock eye", 6, 6),
        "a07_wash": ("Let both washes pass", 4, 2),
        "a07_west": ("Ask at the west door", 3, 11),
        "a07_east": ("Ask at the east door", 13, 11),
        "a07_stair": ("Meet the claim", 8, 14),
    },
    "A08": {
        "a08_recover": ("Retrieve the case", 2, 4),
        "a08_keep": ("Keep coarse and set fine", 6, 8),
        "a08_sign": ("Keep two general and sign", 10, 8),
        "a08_bond": ("Guarantee the claim", 12, 4),
        "a08_terms": ("Agree in confidence", 4, 13),
        "a08_refuse": ("Decline introductions", 8, 13),
        "a08_open": ("Admit the search party", 12, 13),
    },
}


# No names, private clues or destinations in notifications. A milling hour
# occupies its payer through the board decision. Only one scale can be spent.
RULES = (
    Use("a05_cake", "A04 -A05 -A05_Change", "Member", "A05_Change A05_Seven A05_Cake", "A05_Paid",
        "Seven wakes rattle on the slab. The eighth buys a cake. A server brings the meal tabs."),
    Use("a05_beam", "A04 -A05 -A05_Change", "Member", "A05_Change A05_Eight", "A05_Grinding",
        "The beam takes an hour. Eight wakes when it stops. Your companion can read the tabs now."),
    Use("a05_orders", "A04 -A05 -A05_Change", "Member", "A05_Change A05_Pot", "A05_Carrier",
        "The kitchen lends a pot for the orders. One passage. The silver stays in your purse."),
    Use("a05_edge", "A04 -A05 A05_Change", "Member -A05_Grinding", "A05_Introduced A05", "A05_Count",
        "One cloth stays folded for the late sleeper. Tenni offers an introduction at the ferry."),
    Use("a05_turn", "A04 -A05 A05_Change", "Member -A05_Grinding", "A05_Names A05_Errand A05", "A05_Turned",
        "Tenni covers the board too late. The clerk has old names. He stays too close for a parasol."),
    Use("a05_lids", "A04 -A05", "Member -A05_Grinding", "A05_Mark A05", "A05_Tracked",
        "A palm stamped on the returned lids points the way to the shelf."),

    Use("a06_cover", "A05 -A06 -A06_Shade -A06_Reply -A05_Names", "Member", "A06_Shade", "A06_Holding",
        "The parasol blocks the queue's view. Keep both hands on it while another sets down the lid."),
    Use("a06_lid", "A05 -A06 -A06_Reply A06_Shade", "Member -A06_Holding", "A06_Reply A06_Safe", "A06_Offered",
        "A cord stirs below the shelf. Will you wait if asked? Each visitor decides separately."),
    Use("a06_lid", "A05 -A06 -A06_Reply -A06_Shade", "Member", "A06_Reply A06_Description", "A06_Offered",
        "The clerk sees a face. Have a companion lead him uphill before answering the cord."),
    Use("a06_decoy", "A05 -A06 A06_Description -A06_Diverted", "Member -A06_Offered",
        "A06_Diverted A06_Safe", "A06_Guide",
        "A question about wages gets the clerk up the steps. The path is clear."),
    Use("a06_wait", "A05 -A06 A06_Reply A06_Safe -A06_First", "Member", "A06_First", "A06_Invited",
        "One promise made. The other visitor may answer or remain above."),
    Use("a06_join", "A05 -A06 A06_First", "Member -A06_Invited", "A06_Pair A06", "A06_Invited",
        "Two knots slip free. The wash is lifting a ladder."),
    Use("a06_decline", "A05 -A06", "Member -A06_Invited", "A06_Public A06", "A06_Declined",
        "The cord goes slack. Any promise already made stands. A lash grates against stone."),

    Use("a07_strain", "A06 -A07 -A07_Load -A07_Wash", "Member", "A07_Load", "A07_Braced",
        "The ladder lifts. One person holds the load. Another hand can slip an apron beneath the line."),
    Use("a07_apron", "A06 -A07 A07_Load -A07_Wash", "Member -A07_Braced",
        "A07_Wash A07_Intact", "A07_Padded",
        "The rock bites into cloth. The floor rides level. All eight frames are accounted for."),
    Use("a07_wash", "A06 -A07 -A07_Wash", "Member", "A07_Wash A07_Lost", "A07_Missed",
        "The first wash lifts the ladder. The second takes a case. Retrieve it before dividing the stock."),
    Use("a07_west", "A06 -A07 A07_Wash -A07_West", "Member A06_Invited -A07_Contact",
        "A07_West", "A07_Contact A07_West",
        "A shutter closes against the spray. Leave the other conversation to your companion."),
    Use("a07_east", "A06 -A07 A07_Wash -A07_East", "Member A06_Invited -A07_Contact",
        "A07_East", "A07_Contact A07_East",
        "A knock is answered. The second knock belongs to someone else."),
    Use("a07_stair", "A06 -A07 A07_Wash", "Member", "A07", "A07_Witness",
        "The claim names eight frames. The ironworker marked only the blades. Hear the terms on the stair."),

    # The two fixed halves of the bench solution leave one coarse, one fine
    # and two general blades to return. The second signer guarantees the balance.
    Use("a08_recover", "A07 -A08 A07_Lost -A08_Recovered -A08_Settled", "Member",
        "A08_Recovered", "A08_Retrieved",
        "The case scrapes over gravel. The seals hold. Eight blades can go on the bench."),
    Use("a08_keep", "A07 -A08 A07_Intact A07_West A07_East -A08_Draft -A08_Settled",
        "Member A07_Contact", "A08_Draft", "A08_First",
        "A coarse blade for green wood. The set fine for marquetry. The other visitor must check the remaining pairs."),
    Use("a08_keep", "A07 -A08 A08_Recovered A07_West A07_East -A08_Draft -A08_Settled",
        "Member A07_Contact", "A08_Draft", "A08_First",
        "The recovered lot has both fine blades. Reserve the set fine and a coarse. Ask the other visitor to sign."),
    Use("a08_sign", "A07 -A08 A08_Draft -A08_Settled", "Member A07_Contact -A08_First",
        "A08_Settled A08_Four A08_Debt", "A08_Guarantor",
        "Keep the set general and a plain one. Four blades go back against a receipt. The signer owes the balance."),
    Use("a08_bond", "A07 -A08 -A08_Settled", "Member", "A08_Settled A08_Bond A08_Debt", "A08_Guarantor",
        "The recovery hands take a guarantee for the whole claim. No blade changes hands."),
    Use("a08_terms", "A07 -A08 A08_Settled", "Member A07_Contact",
        "A08_Agreed Q2_Trusted A08", "A08_Helper",
        "The ledger closes. The evening rehearsal is starting."),
    Use("a08_refuse", "A07 -A08 A08_Settled", "Member", "Q2_Hidden A08", "A08_Refused",
        "The clerk leaves the last column blank. The evening rehearsal is starting."),
    Use("a08_open", "A07 -A08", "Member", "A08_Seen Q2_Exposed A08", "A08_Admitted",
        "The runner rounds the blind turn. The watchers have seen enough. The evening rehearsal is starting."),
)


_YARD = ((1, "a05_beam"), (2, "a05_edge"), (1, "a06_cover"), (2, "a06_lid"),
         (1, "a06_wait"), (2, "a06_join"))
_DOORS = ((1, "a07_west"), (2, "a07_east"), (2, "a07_stair"))
_BENCH = ((1, "a08_keep"), (2, "a08_sign"))
ROUTES = {
    "intact": _YARD + ((1, "a07_strain"), (2, "a07_apron")) + _DOORS + _BENCH + ((1, "a08_terms"),),
    "recovered": _YARD + ((1, "a07_wash"),) + _DOORS + ((2, "a08_recover"),) + _BENCH + ((2, "a08_refuse"),),
    "refusal": ((2, "a05_orders"), (2, "a05_turn"), (2, "a06_decline"), (2, "a07_wash"),
                (2, "a07_stair"), (2, "a08_bond"), (1, "a08_refuse")),
    "single": ((1, "a05_cake"), (1, "a05_lids"), (1, "a06_lid"), (2, "a06_decoy"), (2, "a06_wait"), (1, "a06_decline"),
               (2, "a07_strain"), (1, "a07_apron"), (2, "a07_east"), (2, "a07_stair"),
               (2, "a08_bond"), (2, "a08_terms")),
    "exposed": ((1, "a05_lids"), (2, "a06_decline"), (2, "a07_wash"), (1, "a07_stair"), (1, "a08_open")),
}
