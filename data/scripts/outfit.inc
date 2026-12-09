@ Outfit system scripts.
@ To use the wardrobe, set an NPC, sign or object in Porymap to run the script
@ Outfit_EventScript_Wardrobe.

Outfit_EventScript_Wardrobe::
	lockall
	msgbox Outfit_Text_WhichOutfit, MSGBOX_DEFAULT
	dynmultipush Outfit_Text_Original, OUTFIT_ORIGINAL
	dynmultipush Outfit_Text_ORAS, OUTFIT_ORAS
	dynmultipush Outfit_Text_Winter, OUTFIT_WINTER
	dynmultipush Outfit_Text_Summer, OUTFIT_SUMMER
	dynmultipush Outfit_Text_Reserved, OUTFIT_RESERVED
	dynmultistack 0, 0, FALSE, 5, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_eq VAR_RESULT, MULTI_B_PRESSED, Outfit_EventScript_Cancel
	special SetPlayerOutfitFromResult
	msgbox Outfit_Text_LooksGreat, MSGBOX_DEFAULT
	releaseall
	end

Outfit_EventScript_Cancel::
	releaseall
	end

Outfit_Text_WhichOutfit:
	.string "Which outfit would you like\n"
	.string "to wear?$"

Outfit_Text_LooksGreat:
	.string "That looks great on you!$"

Outfit_Text_Original:
	.string "Original$"

Outfit_Text_ORAS:
	.string "ORAS$"

Outfit_Text_Winter:
	.string "Winter$"

Outfit_Text_Summer:
	.string "Summer$"

Outfit_Text_Reserved:
	.string "Reserved$"
