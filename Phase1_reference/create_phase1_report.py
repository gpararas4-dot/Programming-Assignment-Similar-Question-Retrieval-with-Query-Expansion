from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
REPORT_PATH = OUTPUT_DIR / "phase1_report.pdf"


def build_report():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdfmetrics.registerFont(TTFont("SegoeUI", r"C:\Windows\Fonts\segoeui.ttf"))
    pdfmetrics.registerFont(TTFont("SegoeUI-Bold", r"C:\Windows\Fonts\segoeuib.ttf"))
    styles = getSampleStyleSheet()
    for style_name in ("Title", "Heading1", "Heading2", "Heading3", "BodyText", "Normal"):
        styles[style_name].fontName = "SegoeUI"
    styles.add(
        ParagraphStyle(
            "GreekTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontName="SegoeUI-Bold",
            spaceAfter=20,
        )
    )
    styles.add(
        ParagraphStyle(
            "GreekBody",
            parent=styles["BodyText"],
            fontName="SegoeUI",
            fontSize=9.5,
            leading=13,
        )
    )

    doc = SimpleDocTemplate(
        str(REPORT_PATH),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Phase 1 - Baseline BM25",
    )

    story = [
        Paragraph("Προγραμματιστική Εργασία", styles["GreekTitle"]),
        Paragraph("Φάση 1 – Baseline ανάκτηση με Elasticsearch και BM25", styles["Heading2"]),
        Paragraph("Αριθμοί μητρώου: 3230316, 3230192", styles["GreekBody"]),
        Spacer(1, 12),
        Paragraph("1. Σκοπός και συλλογή", styles["Heading2"]),
        Paragraph(
            "Σκοπός της πρώτης φάσης είναι η υλοποίηση ενός βασικού συστήματος ανάκτησης "
            "παρόμοιων ερωτήσεων. Η συλλογή IR2026 περιέχει 40.221 έγγραφα, 1.570 ερωτήματα "
            "και 3.765 σχετικές κρίσεις συνάφειας στο αρχείο qrels.txt.",
            styles["GreekBody"],
        ),
        Spacer(1, 8),
        Paragraph("2. Προεπεξεργασία και ευρετήριο", styles["Heading2"]),
        Paragraph(
            "Τα αρχεία της συλλογής παρέχονται σε μορφή JSONL. Κάθε έγγραφο αντιστοιχίστηκε "
            "σε ένα έγγραφο του ευρετηρίου με τα πεδία title και text. Το ευρετήριο "
            "ir2026_phase1 δημιουργήθηκε με έναν primary shard και μηδέν replicas. Χρησιμοποιήθηκε "
            "ο built-in English analyzer του Elasticsearch για lowercasing, stop-word removal "
            "και stemming. Και στα δύο πεδία ορίστηκε η συνάρτηση ομοιότητας BM25.",
            styles["GreekBody"],
        ),
        Spacer(1, 8),
        Paragraph("3. Υλοποίηση αναζήτησης", styles["GreekBody"]),
        Paragraph(
            "Για κάθε ερώτημα εκτελέστηκε ένα multi_match αίτημα στους τομείς title και text. "
            "Το title πήρε boost 2 και το text συντελεστή 1. Οι πρώτοι 50 κανόνας ανακτηθέντων "
            "εγγράφων αποθηκεύτηκαν στη μορφή TREC: query_id, iteration, document_id, rank, "
            "score και run_name.",
            styles["GreekBody"],
        ),
        Spacer(1, 12),
        Paragraph("4. Πειραματική διαδικασία και αποτελέσματα", styles["Heading2"]),
        Paragraph(
            "Παράχθηκαν run αρχεία για βάθη 20, 30 και 50. Η αξιολόγηση πραγματοποιήθηκε με "
            "το trec_eval χρησιμοποιώντας qrels.txt και τα μέτρα MAP, Precision@5, "
            "Precision@10, Precision@15 και Precision@20.",
            styles["GreekBody"],
        ),
        Spacer(1, 8),
    ]

    table_data = [
        ["Βάθος", "MAP", "P@5", "P@10", "P@15", "P@20", "num_rel_ret"],
        ["20", "0.2486", "0.0822", "0.0515", "0.0390", "0.0322", "1011"],
        ["30", "0.2503", "0.0822", "0.0515", "0.0389", "0.0320", "1127"],
        ["50", "0.2520", "0.0822", "0.0515", "0.0389", "0.0320", "1301"],
    ]
    table = Table(table_data, repeatRows=1, colWidths=[1.4 * cm] + [1.5 * cm] * 6)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "SegoeUI-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "SegoeUI"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(PageBreak())
    story.extend(
        [
            Paragraph("5. Συζήτηση αποτελεσμάτων", styles["Heading2"]),
            Paragraph(
                "Το MAP αυξάνεται ελαφρώς από 0.2486 στο depth 20 σε 0.2503 και 0.2520 "
                "στα depth 30 και 50. Αυτό είναι αναμενόμενο, καθώς μια μεγαλύτερη λίστα "
                "ανακτηθέντων εγγράφων επιτρέπει στον μέσο average precision να λάβει υπόψη "
                "σχετικά έγγραφα που εμφανίζονται σε χαμηλότερες θέσεις.",
                styles["GreekBody"],
            ),
            Spacer(1, 8),
            Paragraph(
                "Το P@5 είναι ίδιο και για τα τρία run, 0.0822, επειδή οι μετρικές P@5 εξετάζουν "
                "μόνο τις πρώτες πέντε θέσεις και δεν επηρεάζονται από την παράταση της λίστας "
                "σε 30 ή 50. Παρόμοια συμπεριφορά παρουσιάζουν P@10 και P@15/P@20.",
                styles["GreekBody"],
            ),
            Spacer(1, 8),
            Paragraph(
                "Το πλήθος των σωστά ανακτηθέντων κειμένων αυξάνεται από 1.011 σε 1.127 και "
                "1.301 όταν αυξάνεται το depth από 20 σε 30 και 50. Η βελτίωση είναι αποτέλεσμα "
                "της μεγαλύτερης λίστας, όχι αλλαγής της κατάταξης των πρώτων εγγράφων.",
                styles["GreekBody"],
            ),
            Spacer(1, 12),
            Paragraph("6. Αρχεία υλοποίησης", styles["Heading2"]),
            Paragraph(
                "Ο κώδικας βρίσκεται στο αρχείο phase1_ir.py. Ο pipeline δημιουργεί το "
                "ευρετήριο, ευρετηριάζει όλα τα έγγραφα και παράγει τα τρία run αρχεία. "
                "Η αξιολόγηση γίνεται από το evaluate_phase1.py. Τα αποτελέσματα trec_eval "
                "αποθηκεύονται στο output/.",
                styles["GreekBody"],
            ),
            Spacer(1, 8),
            Paragraph("7. Προβλήματα και λύσεις", styles["Heading2"]),
            Paragraph(
                "Κατά την πρώτη εκτέλεση το cluster αρνήθηκε την κατανομή shards λόγω των "
                "disk watermark ρυθμίσεων του τοπικού μηχανήματος. Η ρύθμιση των cluster "
                "allocation watermarks σε 98%, 99% και 99.5% ανέβασε την κατάσταση του cluster "
                "σε green, και η ευρετηρίαση ολοκληρώθηκε με επιτυχία.",
                styles["GreekBody"],
            ),
            Spacer(1, 12),
            Paragraph("8. Πηγές", styles["Heading2"]),
            Paragraph(
                "1. Elastic Documentation, Elasticsearch and the English/BM25 analyzers and similarities.",
                styles["GreekBody"],
            ),
            Paragraph(
                "2. Hoogeveen, D., Verspoor, K., and Baldwin, T. CQADupStack: "
                "A Benchmark Data Set for Community Question-Answering Research.",
                styles["GreekBody"],
            ),
            Paragraph(
                "3. TREC Evaluation, trec_eval tool.",
                styles["GreekBody"],
            ),
        ]
    )

    doc.build(story)
    print(REPORT_PATH)


if __name__ == "__main__":
    build_report()
