import QtQuick
import QtQuick.Layouts
import "../components"

RowLayout {
    id: archivePage
    spacing: 16

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 1
        spacing: 16

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 224

            ColumnLayout {
                anchors.fill: parent
                spacing: 11

                Column {
                    Layout.fillWidth: true
                    Text { text: "Companion archive review"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Load a local export directory for static inspection — no hardware connection or cloud service"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 34
                    radius: 8
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: archivePathInput.activeFocus ? theme.accent : theme.line
                    TextInput {
                        id: archivePathInput
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        verticalAlignment: TextInput.AlignVCenter
                        color: theme.text
                        font.pixelSize: 11
                        clip: true
                        selectByMouse: true
                        text: session.archivePath
                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            visible: !archivePathInput.text && !archivePathInput.activeFocus
                            text: "~/Documents/kernel-companion/exports/kernel-companion-session-…"
                            color: theme.textMuted
                            font.pixelSize: 10
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    ActionButton {
                        Layout.fillWidth: true
                        primary: true
                        text: "Load archive"
                        enabled: !session.deviceBusy
                        onClicked: session.loadArchive(archivePathInput.text)
                    }
                    ActionButton {
                        Layout.fillWidth: true
                        text: "Synthetic live"
                        onClicked: session.returnToSyntheticLive()
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 9
                    color: session.sourceKind === "archive" ? theme.successSoft : theme.surfaceAlt
                    border.width: 1
                    border.color: session.sourceKind === "archive" ? theme.successBorder : theme.border
                    Column {
                        anchors.fill: parent
                        anchors.margins: 9
                        spacing: 4
                        Text {
                            width: parent.width
                            text: session.archiveStatus
                            color: session.sourceKind === "archive" ? theme.successText : theme.text
                            font.pixelSize: 11
                            font.weight: Font.Medium
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            width: parent.width
                            visible: session.archivePath.length > 0
                            text: session.archivePath
                            color: theme.textMuted
                            font.pixelSize: 9
                            elide: Text.ElideMiddle
                        }
                    }
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true
                    Column {
                        Layout.fillWidth: true
                        Text { text: "Archive metadata"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Session identity, acquisition inventory, and data integrity summary"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    Text { text: session.archiveMetadataModel.length + " fields"; color: theme.textMuted; font.pixelSize: 10 }
                }

                Text {
                    visible: session.archiveMetadataModel.length === 0
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    text: "No archive is loaded. Export a session, paste the export directory above, and choose Load archive."
                    color: theme.textMuted
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                    verticalAlignment: Text.AlignVCenter
                }

                Flickable {
                    visible: session.archiveMetadataModel.length > 0
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    contentWidth: width
                    contentHeight: metadataColumn.implicitHeight
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds

                    ColumnLayout {
                        id: metadataColumn
                        width: parent.width
                        spacing: 6
                        Repeater {
                            model: session.archiveMetadataModel
                            delegate: Rectangle {
                                required property var modelData
                                Layout.fillWidth: true
                                Layout.preferredHeight: 34
                                radius: 7
                                color: theme.surfaceAlt
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 9
                                    anchors.rightMargin: 9
                                    Text { text: modelData.label; color: theme.textMuted; font.pixelSize: 10; Layout.preferredWidth: 128; elide: Text.ElideRight }
                                    Text { Layout.fillWidth: true; text: modelData.value; color: theme.text; font.pixelSize: 11; font.weight: Font.Medium; horizontalAlignment: Text.AlignRight; elide: Text.ElideMiddle }
                                }
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            Layout.topMargin: 4
                            text: "Files"
                            color: theme.textMuted
                            font.pixelSize: 10
                            font.weight: Font.Medium
                        }
                        Flow {
                            Layout.fillWidth: true
                            spacing: 5
                            Repeater {
                                model: session.archiveFileModel
                                delegate: Rectangle {
                                    required property var modelData
                                    width: fileText.implicitWidth + 14
                                    height: 22
                                    radius: 11
                                    color: theme.violetSoft
                                    border.width: 1
                                    border.color: theme.violetBorder
                                    Text {
                                        id: fileText
                                        anchors.centerIn: parent
                                        text: modelData.name
                                        color: theme.violetText
                                        font.pixelSize: 9
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 2
        spacing: 16

        Panel {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true
                    Column {
                        Layout.fillWidth: true
                        Text { text: "Human-readable report"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                        Text { text: "Preview of report.md written beside machine-readable archive files"; color: theme.textMuted; font.pixelSize: 11 }
                    }
                    Text {
                        text: session.archiveReportText.length > 0 ? "report.md" : "not loaded"
                        color: session.archiveReportText.length > 0 ? theme.cyan : theme.textMuted
                        font.pixelSize: 10
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 10
                    color: theme.canvasBg
                    border.width: 1
                    border.color: theme.border
                    clip: true

                    Flickable {
                        anchors.fill: parent
                        anchors.margins: 12
                        contentWidth: width
                        contentHeight: reportText.implicitHeight
                        boundsBehavior: Flickable.StopAtBounds
                        Text {
                            id: reportText
                            width: parent.width
                            text: session.archiveReportText.length > 0
                                ? session.archiveReportText
                                : "Archive reports summarize acquisition inventory, event timing, quality state, export files, and interpretation boundaries.\n\nStatic review populates Analysis, Geometry, Quality, and this Archive page from the same validated companion export format."
                            color: session.archiveReportText.length > 0 ? theme.textSecondary : theme.textMuted
                            font.pixelSize: 11
                            lineHeight: 1.25
                            wrapMode: Text.WordWrap
                        }
                    }
                }
            }
        }

        Panel {
            Layout.fillWidth: true
            Layout.preferredHeight: 214
            padding: 14

            EventTimeline {
                anchors.fill: parent
                events: session.eventModel
            }
        }
    }
}
