"""
מאגר יצירות התחלתי. זה מאגר לדוגמה שאפשר (וכדאי) להרחיב: פשוט מוסיפים שורות P(...).
הערכות אורך, רמת קושי וקצב הן הערכות כלליות, ויש לבדוק אותן מול המהדורה שבה משתמשים.
רמת קושי: 1 עד 5. תקופה: אחת מהרשימה PERIODS ב-config.py.
יצירות שמוסיף המנהל דרך מסך הניהול נשמרות במסד הנתונים ולא כאן.
"""

def P(title, composer_he, composer_en, period, key, minutes, difficulty, tempo, instruments, origin=None):
    return {
        "title": title, "composer_he": composer_he, "composer_en": composer_en,
        "period": period, "key": key, "minutes": minutes, "difficulty": difficulty,
        "tempo": tempo, "instruments": instruments,
        "song_origin": origin,  # לשירים בלבד: "לועזיים" או "ישראליים"
    }

L, A, N, M, AL, V, PR = ("Largo (לארגו)", "Adagio (אדאג'יו)", "Andante (אנדנטה)",
                         "Moderato (מודרטו)", "Allegro (אלגרו)", "Vivace (ויוואצ'ה)", "Presto (פרסטו)")

CATALOG = [
    # --- מתחילים ---
    P("Twinkle, Twinkle, Little Star", "מסורתי", "Traditional", "שירים", "דו מז'ור", 1, 1, N,
      ["פסנתר", "חלילית", "חליל צד", "גיטרה", "קלרינט"], origin="לועזיים"),
    P("Twinkle, Twinkle, Little Star (Variations)", "מסורתי", "Traditional", "שירים", "לה מז'ור", 2, 1, N,
      ["כינור", "ויולה", "צ'לו"], origin="לועזיים"),
    P("Ode to Joy (easy arrangement)", "לודוויג ואן בטהובן", "L. van Beethoven", "קלאסי", "דו מז'ור", 1, 1, M,
      ["פסנתר", "חלילית", "חליל צד", "כינור", "קלרינט", "חצוצרה", "גיטרה", "צ'לו"]),
    P("Minuet in G major", "כריסטיאן פצולד (מיוחס בעבר ליוהן סבסטיאן באך)", "Christian Petzold (attrib. J.S. Bach)",
      "בארוק", "סול מז'ור", 2, 2, M, ["פסנתר", "כינור", "חליל צד", "גיטרה"]),
    P("Trumpet Voluntary", "ג'רמיה קלארק", "Jeremiah Clarke", "בארוק", "רה מז'ור", 3, 3, M, ["חצוצרה"]),
    P("Canon in D", "יוהאן פכלבל", "Johann Pachelbel", "בארוק", "רה מז'ור", 5, 2, N,
      ["פסנתר", "כינור", "צ'לו", "חליל צד", "גיטרה"]),
    P("Träumerei (Kinderszenen)", "רוברט שומאן", "Robert Schumann", "רומנטי", "פה מז'ור", 3, 3, A,
      ["פסנתר", "צ'לו", "כינור"]),
    # --- פסנתר ---
    P("Für Elise", "לודוויג ואן בטהובן", "L. van Beethoven", "קלאסי", "לה מינור", 3, 3, M, ["פסנתר"]),
    P("Prelude in C major, BWV 846", "יוהן סבסטיאן באך", "J.S. Bach", "בארוק", "דו מז'ור", 2, 3, M, ["פסנתר"]),
    P("Piano Sonata No. 16, K. 545 (1st mvt.)", "וולפגנג אמדאוס מוצרט", "W.A. Mozart", "קלאסי",
      "דו מז'ור", 4, 3, AL, ["פסנתר"]),
    P("Moonlight Sonata (1st mvt.)", "לודוויג ואן בטהובן", "L. van Beethoven", "קלאסי",
      "דו דיאז מינור", 6, 4, A, ["פסנתר"]),
    P("Gymnopédie No. 1", "אריק סאטי", "Erik Satie", "מודרני", "רה מז'ור", 3, 2, A, ["פסנתר", "גיטרה"]),
    P("Clair de Lune", "קלוד דביסי", "Claude Debussy", "מודרני", "רה במול מז'ור", 5, 4, N, ["פסנתר"]),
    P("Nocturne Op. 9 No. 2", "פרדריק שופן", "Frédéric Chopin", "רומנטי", "מי במול מז'ור", 4, 4, N, ["פסנתר"]),
    P("Fantaisie-Impromptu, Op. 66", "פרדריק שופן", "Frédéric Chopin", "רומנטי", "דו דיאז מינור", 5, 5, AL, ["פסנתר"]),
    P("La Campanella", "פרנץ ליסט", "Franz Liszt", "רומנטי", "סול דיאז מינור", 5, 5, V, ["פסנתר"]),
    P("Flight of the Bumblebee (arr.)", "ניקולאי רימסקי-קורסקוב", "N. Rimsky-Korsakov", "רומנטי",
      "לה מינור", 2, 5, PR, ["פסנתר", "כינור", "חליל צד", "קלרינט"]),
    # --- כינור / ויולה / צ'לו ---
    P("Concerto in A minor, RV 356 (1st mvt.)", "אנטוניו ויוואלדי", "Antonio Vivaldi", "בארוק",
      "לה מינור", 4, 3, AL, ["כינור"]),
    P("Spring, from The Four Seasons (1st mvt.)", "אנטוניו ויוואלדי", "Antonio Vivaldi", "בארוק",
      "מי מז'ור", 4, 3, AL, ["כינור"]),
    P("Concerto for Two Violins, BWV 1043 (1st mvt.)", "יוהן סבסטיאן באך", "J.S. Bach", "בארוק",
      "רה מינור", 4, 3, V, ["כינור"]),
    P("Méditation from Thaïs", "ז'יל מסנה", "Jules Massenet", "רומנטי", "רה מז'ור", 5, 4, N, ["כינור", "חליל צד"]),
    P("Csárdás", "ויטוריו מונטי", "Vittorio Monti", "רומנטי", "רה מינור", 5, 5, V, ["כינור"]),
    P("Cello Suite No. 1, Prelude", "יוהן סבסטיאן באך", "J.S. Bach", "בארוק", "סול מז'ור", 3, 3, M, ["צ'לו"]),
    P("The Swan (Le Cygne)", "קמיל סן-סאנס", "Camille Saint-Saëns", "רומנטי", "סול מז'ור", 3, 3, N, ["צ'לו"]),
    # --- כלי נשיפה ---
    P("Badinerie", "יוהן סבסטיאן באך", "J.S. Bach", "בארוק", "סי מינור", 2, 4, V, ["חליל צד"]),
    P("Sicilienne, Op. 78", "גבריאל פורה", "Gabriel Fauré", "רומנטי", "סול מינור", 3, 3, N, ["חליל צד"]),
    P("Syrinx", "קלוד דביסי", "Claude Debussy", "מודרני", None, 3, 4, M, ["חליל צד"]),
    P("Flute Concerto No. 1, K. 313 (1st mvt.)", "וולפגנג אמדאוס מוצרט", "W.A. Mozart", "קלאסי",
      "סול מז'ור", 9, 4, AL, ["חליל צד"]),
    P("Clarinet Concerto, K. 622 (2nd mvt., Adagio)", "וולפגנג אמדאוס מוצרט", "W.A. Mozart", "קלאסי",
      "רה מז'ור", 7, 4, A, ["קלרינט"]),
    P("Trumpet Concerto in E-flat (1st mvt.)", "יוזף היידן", "Joseph Haydn", "קלאסי",
      "מי במול מז'ור", 7, 4, AL, ["חצוצרה"]),
    # --- גיטרה ---
    P("Recuerdos de la Alhambra", "פרנסיסקו טארגה", "Francisco Tárrega", "רומנטי", "לה מינור", 5, 4, N, ["גיטרה"]),
    P("Asturias (Leyenda)", "איזאק אלבניז", "Isaac Albéniz", "רומנטי", "מי מינור", 6, 4, AL, ["גיטרה"]),
]
