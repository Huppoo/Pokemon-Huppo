@ Outfit system scripts.
@ To use the wardrobe, set an NPC, sign or object in Porymap to run the script
@ Outfit_EventScript_Wardrobe.

Outfit_EventScript_Wardrobe::
	lockall
	msgbox Outfit_Text_WhichOutfit, MSGBOX_DEFAULT
	dynmultipush Outfit_Text_Classic, OUTFIT_CLASSIC
	dynmultipush Outfit_Text_Ocean, OUTFIT_OCEAN
	dynmultipush Outfit_Text_Sunset, OUTFIT_SUNSET
	dynmultipush Outfit_Text_Frost, OUTFIT_FROST
	dynmultipush Outfit_Text_Aurora, OUTFIT_AURORA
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

Outfit_Text_Classic:
	.string "Classic$"

Outfit_Text_Ocean:
	.string "Ocean$"

Outfit_Text_Sunset:
	.string "Sunset$"

Outfit_Text_Frost:
	.string "Frost$"

Outfit_Text_Aurora:
	.string "Aurora$"
