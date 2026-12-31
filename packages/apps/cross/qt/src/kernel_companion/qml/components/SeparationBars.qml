import QtQuick
import QtQuick.Layouts

ColumnLayout {
    id: separations
    property var rows: []
    spacing: 9

    Repeater {
        model: separations.rows
        delegate: RowLayout {
            required property var modelData
            Layout.fillWidth: true
            spacing: 10

            Column {
                Layout.preferredWidth: 86
                spacing: 1
                Text {
                    text: modelData.label
                    color: theme.textSecondary
                    font.pixelSize: 11
                    font.weight: Font.Medium
                }
                Text {
                    text: modelData.detail
                    color: theme.textMuted
                    font.pixelSize: 8
                    elide: Text.ElideRight
                    width: parent.width
                }
            }
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 8
                Rectangle {
                    anchors.fill: parent
                    radius: 4
                    color: theme.line
                }
                Rectangle {
                    anchors.left: parent.left
                    width: modelData.percent <= 0 ? 0 : Math.max(2, parent.width * Math.min(100, modelData.percent) / 100)
                    height: parent.height
                    radius: 4
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0; color: theme.seriesSecondary }
                        GradientStop { position: 1; color: theme.seriesPrimary }
                    }
                }
            }
            Text {
                text: modelData.count + " · " + modelData.percent.toFixed(1) + "%"
                color: theme.text
                font.pixelSize: 10
                Layout.preferredWidth: 64
                horizontalAlignment: Text.AlignRight
            }
        }
    }
}
