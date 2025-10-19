import aqt
from aqt.qt import *

from . import util
from .card_type import CardType


class AutoProductionDialog(QDialog):
    def __init__(self, parent=None):
        super(QDialog, self).__init__(parent)

        self.setWindowTitle("Migaku Kanji - Create Production from Recognition")
        self.setWindowIcon(util.default_icon())

        lyt = QGridLayout()
        self.setLayout(lyt)

        i = 0
        info_lbl = QLabel(
            "Create Production cards from Recognition cards based on interval criteria.\n\n"
            "Only creates cards that don't already exist in your Production deck.\n\n"
            "Select the interval criteria for Recognition cards:"
        )
        info_lbl.setWordWrap(True)
        lyt.addWidget(info_lbl, i, 0, 1, 2)

        i += 1
        lyt.addWidget(QLabel("<hr>"), i, 0, 1, 2)

        i += 1
        lyt.addWidget(QLabel("Criteria:"), i, 0)
        radio_lyt = QHBoxLayout()
        lyt.addLayout(radio_lyt, i, 1)

        self.known_radio = QRadioButton("Known (interval ≥ 21 days)")
        self.learning_radio = QRadioButton("Learning (interval < 21 days)")
        self.known_radio.setChecked(True)

        radio_lyt.addWidget(self.known_radio)
        radio_lyt.addWidget(self.learning_radio)

        i += 1
        btn_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btn_box.accepted.connect(self.create_cards)
        btn_box.rejected.connect(self.reject)
        lyt.addWidget(btn_box, i, 0, 1, 2)

        self.setFixedSize(self.sizeHint())

    def create_cards(self):
        criteria = "known" if self.known_radio.isChecked() else "learning"

        # Get Recognition kanji matching criteria
        recognition_chars = aqt.mw.migaku_kanji_db.find_recognition_kanji_by_interval(criteria)

        # Filter to new Production characters
        new_chars = aqt.mw.migaku_kanji_db.new_characters(CardType.Production, recognition_chars)

        add_amt = len(new_chars)

        if add_amt < 1:
            criteria_label = "known" if criteria == "known" else "learning"
            QMessageBox.information(
                self,
                "No Cards Created",
                f"No new Production cards to create.\n\n"
                f"All {criteria_label} Recognition kanji already have Production cards.",
            )
            return

        r = util.error_msg_on_error(
            self,
            aqt.mw.migaku_kanji_db.make_cards_from_characters,
            CardType.Production,
            new_chars,
            "Auto Production from Recognition",
        )

        if r:
            criteria_label = "known" if criteria == "known" else "learning"

            # Limit character display to avoid huge message boxes
            if add_amt <= 10:
                char_display = ' '.join(new_chars)
            else:
                char_display = f"{' '.join(new_chars[:10])}... and {add_amt - 10} more"

            QMessageBox.information(
                self,
                "Created Production Cards",
                f"Created {add_amt} Production cards from {criteria_label} Recognition kanji:\n\n{char_display}",
            )
            self.accept()
        else:
            self.reject()

    @classmethod
    def show_modal(cls, parent=None):
        dialog = cls(parent)
        return dialog.exec()
