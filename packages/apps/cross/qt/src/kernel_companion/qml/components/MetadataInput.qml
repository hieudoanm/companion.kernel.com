import QtQuick
import QtQuick.Layouts

ColumnLayout {
    id: root
    property alias text: input.text
    property string label: ""
    property string placeholder: ""
    signal committed()

    spacing: 5

    Text {
        text: root.label
        color: theme.textMuted
        font.pixelSize: 10
        font.weight: Font.Medium
    }

    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 32
        radius: 8
        color: theme.surfaceAlt
        border.width: 1
        border.color: input.activeFocus ? theme.accent : theme.line

        TextInput {
            id: input
            anchors.fill: parent
            anchors.leftMargin: 9
            anchors.rightMargin: 9
            verticalAlignment: TextInput.AlignVCenter
            color: theme.text
            font.pixelSize: 12
            clip: true
            selectByMouse: true
            onEditingFinished: root.committed()

            Text {
                anchors.verticalCenter: parent.verticalCenter
                visible: !input.text && !input.activeFocus
                text: root.placeholder
                color: theme.textMuted
                font.pixelSize: 11
            }
        }
    }
}
