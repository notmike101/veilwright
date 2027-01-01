"""GM only. C09-12 at a common landing. A shared cue never quotes a private telling."""
from goals import Use

STATIONS = {
    "C09": {
        "c09_coat": ("Try the black sleeve", 4, 3),
        "c09_thread": ("Hold the wet thread taut", 12, 3),
        "c09_invite": ("Offer a place for one sentence", 5, 9),
        "c09_names": ("Bargain for five names", 12, 9),
        "c09_dry": ("Return a dry coat", 8, 14),
    },
    "C10": {
        "c10_crew": ("Lay out the wage bill", 3, 3),
        "c10_cook": ("Match the cook's thumbprint", 13, 3),
        "c10_pay": ("Propose three for the cook", 5, 7),
        "c10_sign": ("Countersign the payment", 11, 7),
        "c10_meal": ("Offer eight suppers", 4, 12),
        "c10_hear": ("Defer to the next crossing", 12, 12),
    },
    "C11": {
        "c11_stop": ("Call stop under a latched start", 3, 3),
        "c11_lock": ("Lock the chain", 13, 3),
        "c11_hide": ("Drop a coat over the ladle", 3, 6),
        "c11_wait": ("Wait for a visible answer", 13, 6),
        "c11_repeat": ("Repeat the last order", 3, 9),
        "c11_look": ("Check beneath before lifting", 13, 9),
        "c11_share": ("Protect one shift", 3, 13),
        "c11_leave": ("Decline a wage guarantee", 12, 13),
    },
    "C12": {
        "c12_old": ("Offer the old slip", 3, 3),
        "c12_place": ("Offer the agreed sentence", 8, 3),
        "c12_drill": ("Offer the tested drill", 13, 3),
        "c12_keep": ("Entrust mine to one keeper", 4, 7),
        "c12_pass": ("Withdraw mine or pass", 12, 7),
        "c12_water": ("Hold the shallow bowl", 3, 11),
        "c12_wood": ("Touch wood to water", 13, 11),
        "c12_end": ("Carry the bowl to a guest", 8, 14),
    },
}

# First seat may offer the slip or pass. The other seat chooses a different
# version or passes. Only a version's owner can entrust it or withdraw it.
_TELLINGS = (("-C12_Old -C12_New", 0), ("C12_Old -C12_New", 1),
             ("-C12_Old C12_New", 1), ("C12_Old C12_New", 2))
_RESULTS = ("Silent", "Single", "Pair", "Chorus")

RULES = (
    Use("c09_coat", "C08 -C09 -C09_Worn", "Member", "C09_Worn", "C09_Wearer",
        "One arm in the sleeve. Who can keep the needle from catching?"),
    Use("c09_thread", "C08 -C09 C09_Worn -C09_Stitched", "Member -C09_Wearer",
        "C09_Stitched", "C09_Thread", "The thread slides free. The cuts differ even where the repairs match."),
    Use("c09_invite", "C08 -C09", "Member", "C09_Invite C09", "C09_Host",
        "A stool is set aside. Ask again at the door before leaving a word."),
    Use("c09_names", "C08 -C09", "Member", "C09_Left C09", "C09_Asked",
        "Sol takes his needle and leaves. The seam stays open."),
    *(Use("c09_dry", "C08 -C09 Q8_" + result, "Member", "C09_Dry C09", "C09_Returned", cue)
      for result, cue in (
          ("Missing", "Leave the coat by the door. Keep the search open."),
          ("Scattered", "The coat goes to the night keeper. Set another cup by the bed."),
          ("None", "A dry coat goes home. Sol keeps the sentence for his own table."))),

    Use("c10_crew", "C09 -C10 -C10_Bill B07_Gift", "Member", "C10_Bill", "C10_Reader",
        "Six wages remain. The seventh was given up at the rig. Compare the food bill."),
    Use("c10_crew", "C09 -C10 -C10_Bill -B07_Gift", "Member", "C10_Bill", "C10_Reader",
        "Seven wages. Look for the same thumbprint on the food bill."),
    Use("c10_cook", "C09 -C10 C10_Bill -C10_Match C05_Palm", "Member -C10_Reader",
        "C10_Match", "C10_Cook", "Three sections brought nine counters. Both bills claim the same money."),
    Use("c10_cook", "C09 -C10 C10_Bill -C10_Match -C05_Palm", "Member -C10_Reader",
        "C10_Match", "C10_Cook", "No delivery money. A promise of salvage buys no bread today."),
    Use("c10_pay", "C09 -C10 C10_Match C05_Palm -C10_Vote", "Member", "C10_Vote", "C10_First",
        "Three on the cook's bill. Ask the other hand before pushing them across."),
    # Nine proceeds, cook first, then maker, then crew. Keep any unpaid balance.
    *(Use("c10_sign", "C09 -C10 C10_Vote C05_Palm " + terms, "Member -C10_First",
          "C10_Paid C10 " + debt, "C10_Signed", cue)
      for terms, debt, cue in (
          ("B07_Gift", "C10_Square", "Three to the cook, six to the crew. The repair is still owed in work."),
          ("B07_Repair -B07_Gift", "C10_DueOne", "Three to the cook, six to the crew. One wage and the repair remain."),
          ("-B07_Repair", "C10_DueThree", "Three to the cook, two to the maker, four to the crew. Three wages remain."))),
    Use("c10_meal", "C09 -C10", "Member", "C10_Meal C10", "C10_Server",
        "Eight bowls tonight. Yesterday's cook and crew still have their bills."),
    Use("c10_hear", "C09 -C10", "Member", "C10_Hearing C10", "C10_Witness",
        "Both claims go back unpaid. Ask again at the next open crossing."),

    Use("c11_stop", "C10 -C11 -C11_Stop", "Member", "C11_Stop", "C11_Caller",
        "A glove under the basket! The white start board is still up."),
    Use("c11_lock", "C10 -C11 C11_Stop -C11_Lock", "Member -C11_Caller", "C11_Lock", "C11_Operator",
        "The basket holds. Now test the answering ladle midway through a pull."),
    Use("c11_hide", "C10 -C11 C11_Lock -C11_Hidden", "Member C11_Caller", "C11_Hidden", "C11_Coat",
        "The coat falls across the sight line. The ladle disappears."),
    Use("c11_wait", "C10 -C11 C11_Hidden -C11_Wait", "Member C11_Operator", "C11_Wait", "C11_Waited",
        "No answer, no movement. Exchange places for the last lift."),
    Use("c11_repeat", "C10 -C11 C11_Wait -C11_Order", "Member C11_Operator", "C11_Order", "C11_Relayed",
        "The last order was good when given. A different hand has the rope."),
    Use("c11_look", "C10 -C11 C11_Order -C11_Tested", "Member C11_Caller", "C11_Tested", "C11_Checked",
        "A fresh look catches the spoon underneath. Who covers a lost shift?"),
    *(Use("c11_share", "C10 -C11 C11_Tested Q4_" + proof, "Member", "C11_Share C11", "C11_Payer", cue)
      for proof, cue in (
          ("Sealed", "One shift protected. Teach the stop alone. Keep the account sealed."),
          ("Open", "One shift protected. The witnesses can answer only for what they heard."),
          ("Thin", "One shift protected. The drill cannot settle the old question."))),
    Use("c11_leave", "C10 -C11", "Member", "C11_Declined C11", "C11_Left",
        "The apprentice leaves the peg empty. Who can afford to stop a lift?"),

    Use("c12_old", "C11 -C12 -C12_First -C12_Slip", "Member", "C12_Slip", "C12_Author",
        "One scrap beside the first chair. Its holder may withdraw it."),
    Use("c12_keep", "C11 -C12 C12_Slip -C12_First", "Member C12_Author",
        "C12_First C12_Old", "C12_Done", "One keeper takes the first scrap. The other chair is free."),
    Use("c12_pass", "C11 -C12 -C12_First -C12_Slip", "Member", "C12_First", "C12_Done",
        "The first chair stays quiet. Leave the second choice to the other visitor."),
    Use("c12_pass", "C11 -C12 -C12_First C12_Slip", "Member C12_Author", "C12_First", "C12_Done",
        "The first scrap goes back into a pocket. The second chair is free."),
    Use("c12_place", "C11 -C12 C12_First -C12_Second -C12_Offer C09_Invite", "Member -C12_Done",
        "C12_Offer C12_Place", "C12_Writer", "A place was offered. Confirm the single keeper or withdraw."),
    Use("c12_drill", "C11 -C12 C12_First -C12_Second -C12_Offer C11_Tested", "Member -C12_Done",
        "C12_Offer C12_Drill", "C12_Writer", "The demonstration held. Choose whether to leave it here."),
    Use("c12_keep", "C11 -C12 C12_First -C12_Second C12_Offer", "Member C12_Writer",
        "C12_Second C12_New", "C12_Done", "One keeper takes the second scrap. Set the bowl between you."),
    Use("c12_pass", "C11 -C12 C12_First -C12_Second", "Member -C12_Done",
        "C12_Second", "C12_Done", "Nothing leaves the second chair. Set the bowl between you."),
    Use("c12_water", "C11 -C12 C12_Second -C12_Water", "Member", "C12_Water", "C12_Holder",
        "The water trembles. Will the other hand bring the wood?"),
    *(Use(marker, "C11 -C12 C12_Second " + guard + flags, actor,
          "Q9_" + _RESULTS[count + extra] + " C12", "C12_Finished", cue)
      for marker, guard, actor, extra, cue in (
          ("c12_end", "", "Member", 0, "A guest accepts the bowl. The wood stays by the stove."),
          ("c12_wood", "C12_Water ", "Member -C12_Holder", 1,
           "A guest hears water touch wood. Neither hand could have made that sound alone."))
      for flags, count in _TELLINGS),
)

_PASS = ((1, "c12_pass"), (2, "c12_pass"))
_LEAVE = ((1, "c12_end"),)
_DECLINE = ((1, "c09_dry"), (2, "c10_hear"), (1, "c11_leave"))
_TABLE = ((1, "c09_coat"), (2, "c09_thread"), (1, "c09_invite"), (2, "c10_crew"),
          (1, "c10_cook"), (2, "c10_meal"), (1, "c11_stop"), (2, "c11_lock"),
          (1, "c11_hide"), (2, "c11_wait"), (2, "c11_repeat"), (1, "c11_look"), (2, "c11_share"))
_SLIP = ((1, "c12_old"), (1, "c12_keep"))
ROUTES = {
    "refusal": _DECLINE + _PASS + _LEAVE,
    "silent": _DECLINE + ((1, "c12_old"),) + _PASS + _LEAVE,
    "single": _DECLINE + _SLIP + ((2, "c12_pass"),) + _LEAVE,
    "pair": _TABLE + _SLIP + ((2, "c12_place"), (2, "c12_keep")) + _LEAVE,
    "chorus": _TABLE + _SLIP + ((2, "c12_drill"), (2, "c12_keep"), (2, "c12_water"), (1, "c12_wood")),
}
