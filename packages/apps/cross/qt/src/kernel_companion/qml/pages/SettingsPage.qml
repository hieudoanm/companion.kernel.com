import QtQuick
import QtQuick.Layouts
import "../components"

RowLayout {
    id: settingsRoot
    spacing: 16

    function commitMetadata() {
        session.setSessionMetadata(
            subjectMeta.text,
            operatorMeta.text,
            labelMeta.text,
            notesMeta.text,
            wavelengthsMeta.text
        )
    }

    Panel {
        Layout.fillWidth: true
        Layout.fillHeight: true

        Flickable {
            anchors.fill: parent
            contentWidth: width
            contentHeight: leftCol.implicitHeight
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            ColumnLayout {
                id: leftCol
                width: parent.width
                spacing: 12

                Column {
                    Layout.fillWidth: true
                    Text { text: "Appearance"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Interface palette persisted across launches"; color: theme.textMuted; font.pixelSize: 11 }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 40
                        radius: 10
                        color: theme.isDark ? theme.accentSoft : theme.surfaceAlt
                        border.width: 1
                        border.color: theme.isDark ? theme.accent : theme.border
                        Text { anchors.centerIn: parent; text: "☾  Dark"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: theme.setMode("dark") }
                    }
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 40
                        radius: 10
                        color: !theme.isDark ? theme.accentSoft : theme.surfaceAlt
                        border.width: 1
                        border.color: !theme.isDark ? theme.accent : theme.border
                        Text { anchors.centerIn: parent; text: "☀  Light"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: theme.setMode("light") }
                    }
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }

                Column {
                    Layout.fillWidth: true
                    Text { text: "Acquisition source"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Synthetic development telemetry or live Kernel Flow through kortex"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 64
                        radius: 10
                        color: session.sourceKind === "synthetic" ? theme.accentSoft : theme.surfaceAlt
                        border.width: 1
                        border.color: session.sourceKind === "synthetic" ? theme.accent : theme.border
                        Column {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 2
                            Text { text: "Synthetic Kernel telemetry"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                            Text { text: "Hardware-free validation · deterministic shapes"; color: theme.textMuted; font.pixelSize: 10; width: parent.width; elide: Text.ElideRight }
                        }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: session.useSynthetic() }
                    }
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 64
                        radius: 10
                        color: session.sourceKind === "kernel" ? theme.accentSoft : theme.surfaceAlt
                        border.width: 1
                        border.color: session.sourceKind === "kernel" ? theme.accent : theme.border
                        Column {
                            anchors.fill: parent
                            anchors.margins: 10
                            spacing: 2
                            Text { text: "Live Kernel hardware"; color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                            Text { text: "Official kernel_sdk · requires running kortex"; color: theme.textMuted; font.pixelSize: 10; width: parent.width; elide: Text.ElideRight }
                        }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: session.connectKernel() }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: statusCol.implicitHeight + 20
                    radius: 10
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: theme.border
                    Column {
                        id: statusCol
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 4
                        Row {
                            spacing: 7
                            Rectangle {
                                width: 7; height: 7; radius: 4
                                anchors.verticalCenter: parent.verticalCenter
                                color: session.sourceKind === "kernel" ? theme.success : theme.warning
                            }
                            Text { text: session.hardwareStatus + (session.flowState ? " · " + session.flowState : ""); color: theme.text; font.pixelSize: 12; font.weight: Font.DemiBold }
                        }
                        Text { width: parent.width; text: session.hardwareDetail; color: theme.textMuted; font.pixelSize: 10; wrapMode: Text.WordWrap }
                        Text { width: parent.width; text: "kortex config: /etc/kernel.com/kortex.json on macOS/Linux"; color: theme.textMuted; font.pixelSize: 9; wrapMode: Text.WordWrap }
                    }
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }

                Column {
                    Layout.fillWidth: true
                    Text { text: "Session metadata"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Persisted locally and written to reports, summary metadata, and SNIRF exports"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }

                GridLayout {
                    Layout.fillWidth: true
                    columns: 2
                    columnSpacing: 8
                    rowSpacing: 8

                    MetadataInput {
                        id: subjectMeta
                        Layout.fillWidth: true
                        label: "Subject ID"
                        placeholder: "P01"
                        text: session.subjectId
                        onCommitted: settingsRoot.commitMetadata()
                    }
                    MetadataInput {
                        id: operatorMeta
                        Layout.fillWidth: true
                        label: "Operator"
                        placeholder: "Operator name or initials"
                        text: session.operatorName
                        onCommitted: settingsRoot.commitMetadata()
                    }
                    MetadataInput {
                        id: labelMeta
                        Layout.fillWidth: true
                        label: "Session label"
                        placeholder: "Resting state, task, pilot…"
                        text: session.sessionLabel
                        onCommitted: settingsRoot.commitMetadata()
                    }
                    MetadataInput {
                        id: wavelengthsMeta
                        Layout.fillWidth: true
                        label: "Wavelengths (nm)"
                        placeholder: "690, 905"
                        text: session.wavelengthsText
                        onCommitted: settingsRoot.commitMetadata()
                    }
                    MetadataInput {
                        id: notesMeta
                        Layout.columnSpan: 2
                        Layout.fillWidth: true
                        label: "Session notes"
                        placeholder: "Short operator note stored with the export"
                        text: session.sessionNotes
                        onCommitted: settingsRoot.commitMetadata()
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: "Nominal wavelengths default to Kernel Flow2 (690/905 nm); edit them for another hardware revision before export."
                    color: theme.textMuted
                    font.pixelSize: 9
                    wrapMode: Text.WordWrap
                }

                Item { Layout.fillHeight: true }
            }
        }
    }

    Panel {
        Layout.fillWidth: true
        Layout.fillHeight: true

        Flickable {
            anchors.fill: parent
            contentWidth: width
            contentHeight: rightCol.implicitHeight
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            ColumnLayout {
                id: rightCol
                width: parent.width
                spacing: 12

                Column {
                    Layout.fillWidth: true
                    Text { text: "Offline device workflow"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Local Kernel workflow — no cloud organization or API key required"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    ActionButton {
                        Layout.fillWidth: true
                        text: "Initialize offline"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.initializeOffline()
                    }
                    ActionButton {
                        Layout.fillWidth: true
                        text: "Tune"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.tuneKernel()
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    ActionButton {
                        Layout.fillWidth: true
                        primary: true
                        text: "Lasers on"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.lasersOn()
                    }
                    ActionButton {
                        Layout.fillWidth: true
                        text: "Lasers off"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.lasersOff()
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: "Laser state: " + session.laserStatus + " — always turn lasers off when finished"
                    color: session.laserStatus === "on" ? theme.warning : theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }

                Column {
                    Layout.fillWidth: true
                    Text { text: "Local SNIRF recording"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Uses kortex's offline recording pipeline and waits for the generated SNIRF file; companion export separately writes session.snirf plus report.md"; color: theme.textMuted; font.pixelSize: 11; wrapMode: Text.WordWrap; width: parent.width }
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 32
                        radius: 8
                        color: theme.surfaceAlt
                        border.width: 1
                        border.color: subjectInput.activeFocus ? theme.accent : theme.line
                        TextInput {
                            id: subjectInput
                            anchors.fill: parent
                            anchors.leftMargin: 9
                            anchors.rightMargin: 9
                            verticalAlignment: TextInput.AlignVCenter
                            color: theme.text
                            font.pixelSize: 12
                            clip: true
                            text: session.subjectId
                            Text { anchors.verticalCenter: parent.verticalCenter; visible: !subjectInput.text; text: "Subject ID — P01"; color: theme.textMuted; font.pixelSize: 11 }
                        }
                    }
                    ActionButton {
                        Layout.preferredWidth: 86
                        text: "Start rec"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.startRecording(subjectInput.text)
                    }
                    ActionButton {
                        Layout.preferredWidth: 84
                        text: "Stop rec"
                        enabled: session.sourceKind === "kernel" && !session.deviceBusy
                        onClicked: session.stopRecording()
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: session.recordingStatus
                    color: theme.textMuted
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: theme.line }

                Column {
                    Layout.fillWidth: true
                    spacing: 5
                    Text { text: "Kernel telemetry contract"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text {
                        width: parent.width
                        Layout.fillWidth: true
                        text: "Moments: time × channel × wavelength(red,infrared) × moment(sum,mean,variance). EEG: time × channel × voltage/contact-quality. Retained channels: per-module quality fraction. Geometry-aware channels are constructed from get_flow_locs() when available."
                        color: theme.textMuted
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                }

                Item { Layout.fillHeight: true }
            }
        }
    }
}
