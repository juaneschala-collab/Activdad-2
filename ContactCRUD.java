import javax.swing.*;
import java.awt.*;
import java.io.File;
import java.io.IOException;
import java.io.RandomAccessFile;

public class ContactCRUD extends JFrame {

    private JTextField txtName, txtNumber;
    private JTextArea txtAreaOutput;
    private final String FILE_NAME = "friendsContact.txt";

    public ContactCRUD() {
        setTitle("Gestión de Contactos - CRUD");
        setSize(450, 400);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout(10, 10));

        // Panel superior: Campos de texto
        JPanel panelInputs = new JPanel(new GridLayout(2, 2, 5, 5));
        panelInputs.setBorder(BorderFactory.createEmptyBorder(10, 10, 5, 10));
        panelInputs.add(new JLabel("Nombre:"));
        txtName = new JTextField();
        panelInputs.add(txtName);

        panelInputs.add(new JLabel("Número:"));
        txtNumber = new JTextField();
        panelInputs.add(txtNumber);

        // Panel central: Botones CRUD
        JPanel panelButtons = new JPanel(new FlowLayout());
        JButton btnCreate = new JButton("Create");
        JButton btnRead = new JButton("Read");
        JButton btnUpdate = new JButton("Update");
        JButton btnDelete = new JButton("Delete");

        panelButtons.add(btnCreate);
        panelButtons.add(btnRead);
        panelButtons.add(btnUpdate);
        panelButtons.add(btnDelete);

        // Panel inferior: Área de resultados
        txtAreaOutput = new JTextArea(10, 35);
        txtAreaOutput.setEditable(false);
        JScrollPane scrollPane = new JScrollPane(txtAreaOutput);
        scrollPane.setBorder(BorderFactory.createTitledBorder("Contactos en friendsContact.txt"));

        // Agregar paneles a la ventana
        JPanel topContainer = new JPanel(new BorderLayout());
        topContainer.add(panelInputs, BorderLayout.NORTH);
        topContainer.add(panelButtons, BorderLayout.SOUTH);

        add(topContainer, BorderLayout.NORTH);
        add(scrollPane, BorderLayout.CENTER);

        // Eventos de los botones
        btnCreate.addActionListener(e -> createContact());
        btnRead.addActionListener(e -> readContacts());
        btnUpdate.addActionListener(e -> updateContact());
        btnDelete.addActionListener(e -> deleteContact());
    }

    // 1. CREATE
    private void createContact() {
        try {
            String newName = txtName.getText().trim();
            long newNumber = Long.parseLong(txtNumber.getText().trim());

            if (newName.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Ingresa un nombre.");
                return;
            }

            File file = new File(FILE_NAME);
            if (!file.exists()) {
                file.createNewFile();
            }

            RandomAccessFile raf = new RandomAccessFile(file, "rw");
            boolean found = false;

            while (raf.getFilePointer() < raf.length()) {
                String line = raf.readLine();
                if (line == null || !line.contains("!")) continue;
                String[] parts = line.split("!");
                String name = parts[0];
                long number = Long.parseLong(parts[1]);

                if (name.equalsIgnoreCase(newName) || number == newNumber) {
                    found = true;
                    break;
                }
            }

            if (!found) {
                String entry = newName + "!" + newNumber;
                raf.writeBytes(entry);
                raf.writeBytes(System.lineSeparator());
                JOptionPane.showMessageDialog(this, "Contacto agregado con éxito.");
                txtName.setText("");
                txtNumber.setText("");
                readContacts();
            } else {
                JOptionPane.showMessageDialog(this, "El nombre o número ya existe.");
            }
            raf.close();

        } catch (NumberFormatException ex) {
            JOptionPane.showMessageDialog(this, "El número debe ser un valor numérico válido.");
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this, "Error de archivo: " + ex.getMessage());
        }
    }

    // 2. READ
    private void readContacts() {
        try {
            File file = new File(FILE_NAME);
            if (!file.exists()) {
                txtAreaOutput.setText("El archivo aún no existe. Crea un contacto primero.");
                return;
            }

            RandomAccessFile raf = new RandomAccessFile(file, "r");
            StringBuilder sb = new StringBuilder();

            while (raf.getFilePointer() < raf.length()) {
                String line = raf.readLine();
                if (line == null || !line.contains("!")) continue;
                String[] parts = line.split("!");
                sb.append("Nombre: ").append(parts[0])
                  .append("  |  Número: ").append(parts[1]).append("\n");
            }
            raf.close();

            if (sb.length() == 0) {
                txtAreaOutput.setText("No hay contactos guardados.");
            } else {
                txtAreaOutput.setText(sb.toString());
            }

        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this, "Error al leer: " + ex.getMessage());
        }
    }

    // 3. UPDATE
    private void updateContact() {
        try {
            String targetName = txtName.getText().trim();
            long newNumber = Long.parseLong(txtNumber.getText().trim());

            File file = new File(FILE_NAME);
            if (!file.exists()) {
                JOptionPane.showMessageDialog(this, "No existe el archivo de contactos.");
                return;
            }

            RandomAccessFile raf = new RandomAccessFile(file, "rw");
            boolean found = false;

            while (raf.getFilePointer() < raf.length()) {
                String line = raf.readLine();
                if (line == null || !line.contains("!")) continue;
                String[] parts = line.split("!");
                if (parts[0].equalsIgnoreCase(targetName)) {
                    found = true;
                    break;
                }
            }

            if (found) {
                File tmpFile = new File("temp.txt");
                RandomAccessFile tmpraf = new RandomAccessFile(tmpFile, "rw");

                raf.seek(0);
                while (raf.getFilePointer() < raf.length()) {
                    String line = raf.readLine();
                    if (line == null || !line.contains("!")) continue;
                    String[] parts = line.split("!");

                    if (parts[0].equalsIgnoreCase(targetName)) {
                        line = parts[0] + "!" + newNumber;
                    }
                    tmpraf.writeBytes(line);
                    tmpraf.writeBytes(System.lineSeparator());
                }

                raf.seek(0);
                tmpraf.seek(0);
                while (tmpraf.getFilePointer() < tmpraf.length()) {
                    raf.writeBytes(tmpraf.readLine());
                    raf.writeBytes(System.lineSeparator());
                }

                raf.setLength(tmpraf.length());
                tmpraf.close();
                raf.close();
                tmpFile.delete();

                JOptionPane.showMessageDialog(this, "Contacto actualizado.");
                readContacts();
            } else {
                raf.close();
                JOptionPane.showMessageDialog(this, "El contacto no existe.");
            }

        } catch (NumberFormatException ex) {
            JOptionPane.showMessageDialog(this, "Ingresa un número válido para actualizar.");
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this, "Error al actualizar: " + ex.getMessage());
        }
    }

    // 4. DELETE
    private void deleteContact() {
        try {
            String targetName = txtName.getText().trim();

            File file = new File(FILE_NAME);
            if (!file.exists()) {
                JOptionPane.showMessageDialog(this, "No existe el archivo de contactos.");
                return;
            }

            RandomAccessFile raf = new RandomAccessFile(file, "rw");
            boolean found = false;

            while (raf.getFilePointer() < raf.length()) {
                String line = raf.readLine();
                if (line == null || !line.contains("!")) continue;
                String[] parts = line.split("!");
                if (parts[0].equalsIgnoreCase(targetName)) {
                    found = true;
                    break;
                }
            }

            if (found) {
                File tmpFile = new File("temp.txt");
                RandomAccessFile tmpraf = new RandomAccessFile(tmpFile, "rw");

                raf.seek(0);
                while (raf.getFilePointer() < raf.length()) {
                    String line = raf.readLine();
                    if (line == null || !line.contains("!")) continue;
                    String[] parts = line.split("!");

                    if (parts[0].equalsIgnoreCase(targetName)) {
                        continue; // Omite el contacto a eliminar
                    }
                    tmpraf.writeBytes(line);
                    tmpraf.writeBytes(System.lineSeparator());
                }

                raf.seek(0);
                tmpraf.seek(0);
                while (tmpraf.getFilePointer() < tmpraf.length()) {
                    raf.writeBytes(tmpraf.readLine());
                    raf.writeBytes(System.lineSeparator());
                }

                raf.setLength(tmpraf.length());
                tmpraf.close();
                raf.close();
                tmpFile.delete();

                JOptionPane.showMessageDialog(this, "Contacto eliminado.");
                txtName.setText("");
                txtNumber.setText("");
                readContacts();
            } else {
                raf.close();
                JOptionPane.showMessageDialog(this, "El contacto no existe.");
            }

        } catch (IOException ex) {
            JOptionPane.showMessageDialog(this, "Error al eliminar: " + ex.getMessage());
        }
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            new ContactCRUD().setVisible(true);
        });
    }
}