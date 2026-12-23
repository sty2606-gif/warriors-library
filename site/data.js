// Public catalogue derived from the desktop app's verified starter catalogue.
const SUPER_EDITIONS=[
    "Firestar's Quest", "Bluestar's Prophecy", "SkyClan's Destiny", "Crookedstar's Promise",
    "Yellowfang's Secret", "Tallstar's Revenge", "Bramblestar's Storm", "Moth Flight's Vision",
    "Hawkwing's Journey", "Tigerheart's Shadow", "Crowfeather's Trial", "Squirrelflight's Hope",
    "Graystripe's Vow", "Leopardstar's Honor", "Onestar's Confession", "Riverstar's Home",
    "Ivypool's Heart", "StormClan's Folly", "Darktail's Judgment"
];
const NOVELLA_COLLECTIONS=["The Untold Stories", "Tales from the Clans", "Shadows of the Clans",
                       "Legends of the Clans", "Path of a Warrior", "A Warrior's Spirit", "A Warrior's Choice"];
const MANGA=[
    "Warriors: Graystripe's Adventure", "The Lost Warrior", "Warrior's Refuge", "Warrior's Return",
    "The Rise of Scourge (full color)", "The Rise of Scourge", "Into the Woods", "Escape from the Forest",
    "Return to the Clans", "Warriors: Ravenpaw's Path", "Shattered Peace", "A Clan in Need",
    "The Heart of a Warrior", "Warriors: SkyClan and the Stranger", "The Rescue", "After the Flood",
    "Beyond the Code", "A Shadow in RiverClan", "Winds of Change", "Exile from ShadowClan", "A Thief in ThunderClan"
];
const GRAPHIC_NOVELS=["The Prophecies Begin, Volume 1", "The Prophecies Begin, Volume 2",
                  "The Prophecies Begin, Volume 3", "The New Prophecy, Volume 1"];
const FIELD_GUIDES=["Secrets of the Clans", "Cats of the Clans", "Code of the Clans",
                "Battles of the Clans", "Enter the Clans", "The Ultimate Guide",
                "The Ultimate Guide: Updated and Expanded Edition"];
const SPECIAL=["Into the Wild — Collector's Deluxe Limited Edition"];
const CATS=[
 {"name":"Spottedleaf","clan":"ThunderClan / StarClan","rank":"Medicine cat","eyes":"Amber (official profile does not specify)","coat":"Dappled brown tabby and white","traits":["Comforting","Devoted","Loving","Spiritual"],"relationships":["Siblings: Redtail, Willowpelt, Leopardfoot, Patchpelt","Important connection: Firestar"],"description":"A gentle medicine cat whose warmth and faith continue to guide cats through dreams and signs. This profile avoids later-story details.","slug":"spottedleaf","favorite":true},
 {"name":"Firestar","clan":"ThunderClan / StarClan","rank":"Leader (formerly kittypet, apprentice, warrior)","eyes":"Green","coat":"Flame-coloured ginger tabby","traits":["Brave","Loyal","Compassionate","Determined"],"relationships":["Mate: Sandstorm","Friend: Graystripe"],"description":"A former house cat who finds a home among the forest Clans and grows into a respected leader.","slug":"firestar"},
 {"name":"Bluestar","clan":"ThunderClan / StarClan","rank":"Leader; formerly deputy","eyes":"Blue","coat":"Blue-gray fur","traits":["Wise","Dignified","Protective","Strong-willed"],"relationships":["Mentor to several ThunderClan apprentices"],"description":"A respected ThunderClan leader remembered for her strength and dedication to her Clan.","slug":"bluestar"},
 {"name":"Graystripe","clan":"ThunderClan / StarClan","rank":"Warrior; later elder","eyes":"Amber","coat":"Long-haired gray fur","traits":["Friendly","Loyal","Good-humoured","Courageous"],"relationships":["Close friend: Firestar"],"description":"A sociable and loyal ThunderClan cat known for his close friendship with Firestar.","slug":"graystripe"},
 {"name":"Ravenpaw","clan":"Formerly ThunderClan; later barn","rank":"Former apprentice","eyes":"Green","coat":"Black fur","traits":["Gentle","Nervous","Kind","Resilient"],"relationships":["Friends: Barley, Firestar"],"description":"A sensitive cat whose path takes him beyond the forest Clan life he first knew.","slug":"ravenpaw"},
 {"name":"Yellowfang","clan":"ShadowClan / StarClan","rank":"Medicine cat","eyes":"Orange","coat":"Gray, broad-faced she-cat","traits":["Blunt","Caring","Experienced","Stubborn"],"relationships":["Former Clan: ShadowClan","Later serves ThunderClan"],"description":"A sharp-tongued but deeply caring medicine cat with extensive knowledge of herbs and healing.","slug":"yellowfang"},
 {"name":"Jayfeather","clan":"ThunderClan","rank":"Medicine cat","eyes":"Clouded blue","coat":"Gray tabby tom","traits":["Sarcastic","Perceptive","Independent","Dedicated"],"relationships":["Littermates: Lionblaze and Hollyleaf"],"description":"A sharp-witted ThunderClan medicine cat with a strong sense of duty.","slug":"jayfeather"},
 {"name":"Tigerstar","clan":"ShadowClan / StarClan listing","rank":"Former ThunderClan warrior; ShadowClan leader","eyes":"Amber","coat":"Dark brown tabby tom","traits":["Ambitious","Intimidating","Cunning"],"relationships":["Former mentor: Thistleclaw"],"description":"A powerful and controversial cat whose ambition shapes many Clan histories.","slug":"tigerstar"},
 {"name":"Squirrelflight","clan":"ThunderClan","rank":"Deputy","eyes":"Green","coat":"Dark ginger she-cat","traits":["Energetic","Headstrong","Loyal","Caring"],"relationships":["Mate: Bramblestar"],"description":"A spirited ThunderClan cat known for her determination and fierce loyalty.","slug":"squirrelflight"},
 {"name":"Leafpool","clan":"ThunderClan / StarClan","rank":"Medicine cat","eyes":"Amber","coat":"Brown tabby she-cat","traits":["Gentle","Thoughtful","Compassionate","Dedicated"],"relationships":["Sister: Squirrelflight"],"description":"A thoughtful medicine cat guided by compassion and a deep commitment to helping others.","slug":"leafpool"},
 {"name":"Dovewing","clan":"ShadowClan","rank":"Warrior","eyes":"Pale green","coat":"Pale gray she-cat","traits":["Sensitive","Loyal","Perceptive","Courageous"],"relationships":["Mate: Tigerheart"],"description":"A perceptive cat whose story spans changing Clan loyalties and family ties.","slug":"dovewing"},
 {"name":"Crowfeather","clan":"WindClan","rank":"Warrior","eyes":"Blue","coat":"Dark gray tom","traits":["Reserved","Proud","Determined"],"relationships":["Clan: WindClan"],"description":"A guarded and independent WindClan warrior with a complicated history.","slug":"crowfeather"},
 {"name":"Mapleshade","clan":"The Place of No Stars","rank":"Dark Forest cat","eyes":"Green","coat":"Tortoiseshell-and-white she-cat","traits":["Vengeful","Determined","Manipulative"],"relationships":["Formerly associated with RiverClan"],"description":"A figure from Clan history whose story is best approached after the relevant novella.","slug":"mapleshade"},
 {"name":"Scourge","clan":"Unknown / BloodClan","rank":"Former BloodClan leader","eyes":"Ice-blue","coat":"Small black tom with white paw tips","traits":["Fierce","Independent","Formidable"],"relationships":["Associated with BloodClan"],"description":"A fearsome cat associated with the Twolegplace group known as BloodClan.","slug":"scourge"},
 {"name":"Mothwing","clan":"RiverClan","rank":"Medicine cat","eyes":"Amber","coat":"Golden tabby she-cat","traits":["Practical","Independent","Caring","Resourceful"],"relationships":["Clan: RiverClan"],"description":"A practical RiverClan medicine cat known for her skill and independent judgement.","slug":"mothwing"},
 {"name":"Gray Wing","clan":"Ancient cats / StarClan","rank":"Founder-era cat","eyes":"Blue","coat":"Gray tom","traits":["Patient","Compassionate","Protective","Wise"],"relationships":["Part of the ancient group whose journeys precede the modern Clans"],"description":"A thoughtful cat from the earliest days of the Clans.","slug":"gray-wing"},
];
const CAT_FILTERS=["All", "ThunderClan", "ShadowClan", "RiverClan", "WindClan", "SkyClan",
               "StarClan", "BloodClan", "Rogue", "Kittypet", "Ancient cats", "The Place of No Stars"];
const BOOKS=[...SUPER_EDITIONS,...NOVELLA_COLLECTIONS,...MANGA,...GRAPHIC_NOVELS,...FIELD_GUIDES,...SPECIAL];
