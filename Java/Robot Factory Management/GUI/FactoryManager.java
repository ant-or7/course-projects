package GUI;
import javax.swing.*;
import java.awt.Color;
import java.awt.Font;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import Entity.*;
import File.*;
public class FactoryManager extends JFrame implements ActionListener{
	Font font15 = new Font("Cambria",Font.BOLD,15);
	Font font20 = new Font("Cambria",Font.BOLD,20);
	Font font25 = new Font("Cambria",Font.BOLD,25);
	

	JLabel title, robotSubTitle, engineerSubTitle;
	JLabel robotSlotLabel, robotNameLabel, robotIdLabel, robotLevelLabel, robotPriceLabel, robotEngSizeLabel, robotCompletedLabel;
	JTextField robotSlotField, robotNameField, robotIdField, robotLevelField, robotPriceField, robotEngSizeField, robotCompletedField;
	JButton robotAddBtn, robotUpdateBtn, robotRemoveBtn;

	JLabel engRobotSlotLabel, engPosLabel, engNameLabel, engDeptLabel, engSalaryLabel;
	JTextField engRobotSlotField, engPosField, engNameField, engDeptField, engSalaryField;
	JButton engAddBtn, engUpdateBtn, engRemoveBtn;

	JTextArea screen;

	Robot robots[] = new Robot[100];

	public FactoryManager(){
		super("Robot Factory Manager");
		this.setSize(900,750);
		this.setLocationRelativeTo(null);
		this.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
		this.setLayout(null);

		this.setIconImage(new ImageIcon("./images/icon.jpg").getImage());

		FileIO.loadFromFile(robots);

		int x=10,y=10,w=150,h=25,vGap=h+5;

		//title = createLabel("Robot Factory Manager",x,y,2*w,h);
		
		robotSubTitle = createLabel("Create New Robot",x,y+=vGap,2*w,h);
		robotSubTitle.setFont(font25);
		robotSlotLabel = createLabel("Slot No",x,y+=vGap,w,h);
		robotSlotField = createTextField("",x+w,y,w,h);
		robotNameLabel = createLabel("Robot Name",x,y+=vGap,w,h);
		robotNameField = createTextField("",x+w,y,w,h);
		robotIdLabel = createLabel("Robot ID",x,y+=vGap,w,h);
		robotIdField = createTextField("",x+w,y,w,h);
		robotLevelLabel = createLabel("AI Level",x,y+=vGap,w,h);
		robotLevelField = createTextField("",x+w,y,w,h);
		robotPriceLabel = createLabel("Price",x,y+=vGap,w,h);
		robotPriceField = createTextField("",x+w,y,w,h);
		robotEngSizeLabel = createLabel("No. Engineers",x,y+=vGap,w,h);
		robotEngSizeField = createTextField("",x+w,y,w,h);
		robotAddBtn = createButton("Create Robot",x,y+=vGap,2*w,h);
		robotAddBtn.setBackground(Color.GREEN);
		robotAddBtn.setForeground(Color.BLACK);
		robotRemoveBtn = createButton("Remove Robot",x,y+=vGap,2*w,h);
		robotRemoveBtn.setBackground(Color.RED);
		robotCompletedLabel = createLabel("Completed %",x,y+=vGap,w,h);
		robotCompletedField = createTextField("",x+w,y,w,h);
		robotUpdateBtn = createButton("Update",x,y+=vGap,2*w,h);
		
		

		engineerSubTitle = createLabel("Assign Engineer",x,y+=vGap,2*w,h+10);
		engineerSubTitle.setFont(font25);
		engRobotSlotLabel = createLabel("Robot Slot",x,y+=vGap+10,w,h);
		engRobotSlotField = createTextField("",x+w,y,w,h);
		engPosLabel = createLabel("Position No",x,y+=vGap,w,h);
		engPosField = createTextField("",x+w,y,w,h);
		engNameLabel = createLabel("Eng. Name",x,y+=vGap,w,h);
		engNameField = createTextField("",x+w,y,w,h);
		engDeptLabel = createLabel("Department",x,y+=vGap,w,h);
		engDeptField = createTextField("",x+w,y,w,h);
		engSalaryLabel = createLabel("Salary",x,y+=vGap,w,h);
		engSalaryField = createTextField("",x+w,y,w,h);
		engAddBtn = createButton("Assign Engineer",x,y+=vGap,2*w,h);
		engAddBtn.setBackground(Color.GREEN);
		engAddBtn.setForeground(Color.BLACK);
		engUpdateBtn = createButton("Update",x,y+=vGap,w-5,h);
		engRemoveBtn = createButton("Remove",x+w+5,y,w-5,h);
		engRemoveBtn.setBackground(Color.RED);

		screen = new JTextArea();
		screen.setFont(font20);
		screen.setEditable(false);
		JScrollPane jsp = new JScrollPane(screen);
		jsp.setBounds(350,50,520,600);
		this.add(jsp);
		updateScreen();

		JLabel background = new JLabel(new ImageIcon("./images/bg1.jpg"));
		background.setBounds(0,0,900,750);
		this.add(background);

		this.setVisible(true);
	}

	public JLabel createLabel(String text,int x,int y,int w,int h){
		JLabel component = new JLabel(text);
		component.setBounds(x,y,w,h);
		component.setFont(font20);
		//component.setOpaque(true);
		//component.setBackground(Color.WHITE);
		component.setForeground(Color.BLACK);
		this.add(component);
		return component;
	}

	public JTextField createTextField(String text,int x,int y,int w,int h){
		JTextField component = new JTextField(text);
		component.setBounds(x,y,w,h);
		component.setFont(font15);
		component.setBackground(Color.WHITE);
		component.setForeground(Color.BLACK);
		this.add(component);
		return component;
	}

	public JButton createButton(String text,int x,int y,int w,int h){
		JButton component = new JButton(text);
		component.setBounds(x,y,w,h);
		component.setFont(font20);
		component.setBackground(Color.BLUE);
		component.setForeground(Color.WHITE);
		component.addActionListener(this);
		this.add(component);
		return component;
	}

	public void actionPerformed(ActionEvent e){
		if(e.getSource() == robotAddBtn){
			int slotNo = Integer.parseInt(robotSlotField.getText());
			String rname = robotNameField.getText();
			String id = robotIdField.getText();
			int level = Integer.parseInt(robotLevelField.getText());
			double price = Double.parseDouble(robotPriceField.getText());
			int engSize = Integer.parseInt(robotEngSizeField.getText());
			if(robots[slotNo]==null){
				robots[slotNo] = new Robot(rname,id,level,0,price,engSize);
				FileIO.writeRobot(slotNo,robots[slotNo]);
				updateScreen();
			}
			else{
				JOptionPane.showMessageDialog(this,"Slot No Already Taken.");
			}
		}
		else if(e.getSource() == robotUpdateBtn){
			String text=robotSlotField.getText();
			String Btext=robotCompletedField.getText();
			if(text.isEmpty() || Btext.isEmpty()){
				JOptionPane.showMessageDialog(this,"Fill all the required fields ");
				return;
			}
			int slotNo = Integer.parseInt(robotSlotField.getText());
			double battery = Double.parseDouble(robotCompletedField.getText());
			if(robots[slotNo]!=null){
				robots[slotNo].updateRate(battery);
				FileIO.updateRobotRate(slotNo,battery,robots);
				updateScreen();
			}
			else{
				JOptionPane.showMessageDialog(this,"No Robot Found At Slot "+slotNo);
			}
		}
		else if(e.getSource() == robotRemoveBtn){
			int slotNo = Integer.parseInt(robotSlotField.getText());
			if(robots[slotNo]!=null){
				robots[slotNo]=null;
				FileIO.removeRobot(slotNo);
				updateScreen();
			}
			else{
				JOptionPane.showMessageDialog(this,"No Robot Found At Slot "+slotNo);
			}
		}
		else if(e.getSource() == engAddBtn){
			int slotNo = Integer.parseInt(engRobotSlotField.getText());
			int posNo = Integer.parseInt(engPosField.getText());
			String name = engNameField.getText();
			String dept = engDeptField.getText();
			double salary = Double.parseDouble(engSalaryField.getText());
			Engineer eng = new Engineer(name,dept,salary);
			robots[slotNo].addEngineers(posNo,eng);
			FileIO.writeEngineer(slotNo,posNo,eng);
			updateScreen();
		}
		else if(e.getSource() == engUpdateBtn){

		}
		else if(e.getSource() == engRemoveBtn){
			int slotNo = Integer.parseInt(engRobotSlotField.getText());
			int posNo = Integer.parseInt(engPosField.getText());
			if(robots[slotNo]!=null && robots[slotNo].getEngineer(posNo)!=null){
				robots[slotNo].removeEngineer(posNo);
				FileIO.removeEngineer(slotNo,posNo);
				updateScreen();
			}
			else{
				JOptionPane.showMessageDialog(this,"No Engineer Found At That Position.");
			}
		}
	}

	public void updateScreen(){
		String allRobotData = "";
		for(int i=0;i<robots.length;i++){
			if(robots[i]!=null){
				allRobotData += (i+1)+". "+robots[i].getshowDetails();
			}
		}
		screen.setText(allRobotData);
	}
}
