import QtQuick
import QtQuick.Layouts
import "../components"

RowLayout {
    id: channelsPage
    spacing: 16
    property string separationFilter: "all"
    property string stateFilter: "all"

    function applyFilters() {
        var moduleValue = moduleInput.text.trim().length ? parseInt(moduleInput.text) : -1
        if (isNaN(moduleValue)) moduleValue = -1
        session.setChannelFilter(searchInput.text, moduleValue, separationFilter, stateFilter)
    }

    function filterButton(text, value, active) {
        return text
    }

    Panel {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 3

        ColumnLayout {
            anchors.fill: parent
            spacing: 11

            RowLayout {
                Layout.fillWidth: true
                Column {
                    Layout.fillWidth: true
                    Text { text: "Optical channel inspector"; color: theme.text; font.pixelSize: 14; font.weight: Font.DemiBold }
                    Text { text: "Search, filter, and select individual source-detector measurement channels"; color: theme.textMuted; font.pixelSize: 11 }
                }
                Text {
                    text: session.channelResultCount + " matched · " + session.channelInventoryModel.length + " shown"
                    color: theme.textMuted
                    font.pixelSize: 10
                }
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
                    border.color: searchInput.activeFocus ? theme.accent : theme.line
                    TextInput {
                        id: searchInput
                        anchors.fill: parent
                        anchors.leftMargin: 9
                        anchors.rightMargin: 9
                        verticalAlignment: TextInput.AlignVCenter
                        color: theme.text
                        font.pixelSize: 11
                        clip: true
                        selectByMouse: true
                        onTextChanged: channelsPage.applyFilters()
                        Text { anchors.verticalCenter: parent.verticalCenter; visible: !searchInput.text; text: "Search key, module, source, detector, state…"; color: theme.textMuted; font.pixelSize: 10 }
                    }
                }
                Rectangle {
                    Layout.preferredWidth: 82
                    Layout.preferredHeight: 32
                    radius: 8
                    color: theme.surfaceAlt
                    border.width: 1
                    border.color: moduleInput.activeFocus ? theme.accent : theme.line
                    TextInput {
                        id: moduleInput
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8
                        verticalAlignment: TextInput.AlignVCenter
                        color: theme.text
                        font.pixelSize: 11
                        clip: true
                        inputMethodHints: Qt.ImhDigitsOnly
                        onTextChanged: channelsPage.applyFilters()
                        Text { anchors.verticalCenter: parent.verticalCenter; visible: !moduleInput.text; text: "Module"; color: theme.textMuted; font.pixelSize: 10 }
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 6
                Repeater {
                    model: [
                        { label: "All", value: "all" },
                        { label: "Long", value: "long" },
                        { label: "Short", value: "short" }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        Layout.preferredWidth: 58
                        Layout.preferredHeight: 25
                        radius: 12
                        color: channelsPage.separationFilter === modelData.value ? theme.accentSoft : "transparent"
                        border.width: 1
                        border.color: channelsPage.separationFilter === modelData.value ? theme.accent : theme.border
                        Text { anchors.centerIn: parent; text: modelData.label; color: theme.textSecondary; font.pixelSize: 10 }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { channelsPage.separationFilter = modelData.value; channelsPage.applyFilters() } }
                    }
                }
                Rectangle { width: 1; height: 18; color: theme.line }
                Repeater {
                    model: [
                        { label: "Any", value: "all" },
                        { label: "Valid", value: "valid" },
                        { label: "Intermittent", value: "intermittent" },
                        { label: "Invalid", value: "invalid" }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        Layout.preferredWidth: modelData.value === "intermittent" ? 82 : 58
                        Layout.preferredHeight: 25
                        radius: 12
                        color: channelsPage.stateFilter === modelData.value ? theme.accentSoft : "transparent"
                        border.width: 1
                        border.color: channelsPage.stateFilter === modelData.value ? theme.accent : theme.border
                        Text { anchors.centerIn: parent; text: modelData.label; color: theme.textSecondary; font.pixelSize: 10 }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { channelsPage.stateFilter = modelData.value; channelsPage.applyFilters() } }
                    }
                }
                Item { Layout.fillWidth: true }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 25
                color: "transparent"
                Row {
                    anchors.fill: parent
                    spacing: 6
                    Text { width: 30; text: "Index"; color: theme.textMuted; font.pixelSize: 9 }
                    Text { width: 150; text: "Source → detector"; color: theme.textMuted; font.pixelSize: 9 }
                    Text { width: 52; text: "Sep."; color: theme.textMuted; font.pixelSize: 9 }
                    Text { width: 45; text: "Avail."; color: theme.textMuted; font.pixelSize: 9 }
                    Text { width: 70; text: "State"; color: theme.textMuted; font.pixelSize: 9 }
                    Text { width: 60; text: "Geometry"; color: theme.textMuted; font.pixelSize: 9 }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 10
                color: theme.surfaceAlt
                border.width: 1
                border.color: theme.border
                clip: true

                Flickable {
                    anchors.fill: parent
                    contentWidth: width
                    contentHeight: channelRows.implicitHeight
                    boundsBehavior: Flickable.StopAtBounds
                    clip: true

                    Column {
                        id: channelRows
                        width: parent.width
                        Repeater {
                            model: session.channelInventoryModel
                            delegate: Rectangle {
                                required property var modelData
                                width: channelRows.width
                                height: 34
                                color: session.selectedChannelIndex === modelData.index ? theme.accentSoft : (rowMouse.containsMouse ? theme.hover : "transparent")
                                Row {
                                    anchors.fill: parent
                                    anchors.leftMargin: 0
                                    anchors.rightMargin: 6
                                    spacing: 6
                                    Text { width: 30; text: modelData.index; color: theme.textMuted; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter; leftPadding: 10 }
                                    Text { width: 150; text: modelData.identity; color: theme.text; font.pixelSize: 10; font.weight: Font.Medium; elide: Text.ElideRight; anchors.verticalCenter: parent.verticalCenter }
                                    Text { width: 52; text: modelData.separationText; color: theme.textSecondary; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                                    Text { width: 45; text: modelData.availabilityText; color: modelData.availability >= 95 ? theme.success : theme.warning; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                                    Text { width: 70; text: modelData.state + " · " + modelData.separationClass; color: modelData.state === "valid" ? theme.successText : theme.warning; font.pixelSize: 9; elide: Text.ElideRight; anchors.verticalCenter: parent.verticalCenter }
                                    Text { width: 60; text: modelData.geometryText; color: theme.textMuted; font.pixelSize: 9; elide: Text.ElideRight; anchors.verticalCenter: parent.verticalCenter }
                                }
                                MouseArea {
                                    id: rowMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: session.selectChannel(modelData.index)
                                }
                            }
                        }
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: session.channelInventoryModel.length === 0
                    text: "No channels match the current filters"
                    color: theme.textMuted
                    font.pixelSize: 11
                }
            }
        }
    }

    Panel {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.preferredWidth: 2

        ColumnLayout {
            anchors.fill: parent
            spacing: 12

            Column {
                Layout.fillWidth: true
                Text {
                    text: session.selectedChannel.identity || "No channel selected"
                    color: theme.text
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                    width: parent.width
                }
                Text {
                    text: session.selectedChannel.key ? session.selectedChannel.key + " · " + session.selectedChannel.summaryText : "Select a row from the inventory"
                    color: theme.textMuted
                    font.pixelSize: 10
                    elide: Text.ElideMiddle
                    width: parent.width
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                Rectangle {
                    Layout.fillWidth: true; Layout.preferredHeight: 54; radius: 9; color: theme.surfaceAlt
                    Column { anchors.fill: parent; anchors.margins: 8; spacing: 2
                        Text { text: "Availability"; color: theme.textMuted; font.pixelSize: 9 }
                        Text { text: session.selectedChannel.availabilityText || "—"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; Layout.preferredHeight: 54; radius: 9; color: theme.surfaceAlt
                    Column { anchors.fill: parent; anchors.margins: 8; spacing: 2
                        Text { text: "Separation"; color: theme.textMuted; font.pixelSize: 9 }
                        Text { text: session.selectedChannel.separationText || "—"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; Layout.preferredHeight: 54; radius: 9; color: theme.surfaceAlt
                    Column { anchors.fill: parent; anchors.margins: 8; spacing: 2
                        Text { text: "State"; color: theme.textMuted; font.pixelSize: 9 }
                        Text { text: session.selectedChannel.state || "—"; color: theme.text; font.pixelSize: 15; font.weight: Font.DemiBold }
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Text { text: "Selected-channel ΔOD traces"; color: theme.text; font.pixelSize: 13; font.weight: Font.DemiBold }
                Item { Layout.fillWidth: true }
                Row {
                    spacing: 10
                    Row { spacing: 4; Rectangle { width: 8; height: 3; color: theme.seriesPrimary; anchors.verticalCenter: parent.verticalCenter } Text { text: "red"; color: theme.textMuted; font.pixelSize: 9 } }
                    Row { spacing: 4; Rectangle { width: 8; height: 3; color: theme.seriesSecondary; anchors.verticalCenter: parent.verticalCenter } Text { text: "infrared"; color: theme.textMuted; font.pixelSize: 9 } }
                }
            }

            DualTraceChart {
                Layout.fillWidth: true
                Layout.fillHeight: true
                redValues: session.selectedChannel.redSeries || []
                infraredValues: session.selectedChannel.infraredSeries || []
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2
                columnSpacing: 8
                rowSpacing: 8
                Repeater {
                    model: [
                        { label: "Red photon count", value: session.selectedChannel.redCount ? session.selectedChannel.redCount.toExponential(2) : "—" },
                        { label: "Infrared photon count", value: session.selectedChannel.infraredCount ? session.selectedChannel.infraredCount.toExponential(2) : "—" },
                        { label: "Mean-time shift", value: session.selectedChannel.redMeanShift !== undefined ? session.selectedChannel.redMeanShift.toFixed(1) + " / " + session.selectedChannel.infraredMeanShift.toFixed(1) + " ps" : "—" },
                        { label: "Variance shift", value: session.selectedChannel.redVarianceShift !== undefined ? session.selectedChannel.redVarianceShift.toFixed(1) + " / " + session.selectedChannel.infraredVarianceShift.toFixed(1) + "%" : "—" }
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        Layout.fillWidth: true
                        Layout.preferredHeight: 50
                        radius: 9
                        color: theme.surfaceAlt
                        Column {
                            anchors.fill: parent
                            anchors.margins: 8
                            spacing: 2
                            Text { text: modelData.label; color: theme.textMuted; font.pixelSize: 9 }
                            Text { text: modelData.value; color: theme.text; font.pixelSize: 12; font.weight: Font.Medium; elide: Text.ElideRight; width: parent.width }
                        }
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: "Traces are normalized ΔOD display shapes for inspection. Photon counts and moment shifts summarize the native Kernel moment stream; no hemoglobin conversion is implied."
                color: theme.textMuted
                font.pixelSize: 10
                wrapMode: Text.WordWrap
            }
        }
    }
}
