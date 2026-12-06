package File;
import Entity.*;
import java.io.*;
import java.util.Scanner;
public class FileIO{

	public static void loadFromFile(Robot[] robots){
		try{
			Scanner sc = new Scanner(new File("file/Robots.txt"));
			while(sc.hasNextLine()){
				String line = sc.nextLine().trim();
				if(line.isEmpty()) continue;
				String[] p = line.split(";");
				int slot = Integer.parseInt(p[0]);
				String rname = p[1];
				String id = p[2];
				int level = Integer.parseInt(p[3]);
				double rate = Double.parseDouble(p[4]);
				double price = Double.parseDouble(p[5]);
				int engSize = Integer.parseInt(p[6]);
				robots[slot] = new Robot(rname,id,level,rate,price,engSize);
			}
			sc.close();
		}catch(Exception e){
			System.out.println("Robots.txt not found.");
		}
		try{
			Scanner sc = new Scanner(new File("file/Engineers.txt"));
			while(sc.hasNextLine()){
				String line = sc.nextLine().trim();
				if(line.isEmpty()) continue;
				String[] p = line.split(";");
				int slotNo = Integer.parseInt(p[0]);
				int posNo = Integer.parseInt(p[1]);
				String name = p[2];
				String dept = p[3];
				double salary = Double.parseDouble(p[4]);
				if(robots[slotNo]!=null){
					robots[slotNo].addEngineers(posNo,new Engineer(name,dept,salary));
				}
			}
			sc.close();
		}catch(Exception e){
			System.out.println("Engineers.txt not found.");
		}
	}

	public static void writeRobot(int slotNo, Robot r){
		try{
			FileWriter fw = new FileWriter("file/Robots.txt",true);
			fw.write(slotNo+";"+r.getRname()+";"+r.getId()+";"+r.getLevel()+";"+r.getRate()+";"+r.getPrice()+";"+r.getEngineerArraySize()+"\n");
			fw.close();
		}catch(Exception e){
			System.out.println("Error writing Robots.txt");
		}
	}

	public static void updateRobotRate(int slotNo, double newRate, Robot[] robots){
		try{
			Scanner sc = new Scanner(new File("file/Robots.txt"));
			StringBuilder sb = new StringBuilder();
			while(sc.hasNextLine()){
				String line = sc.nextLine().trim();
				if(line.isEmpty()) continue;
				String[] p = line.split(";");
				if(Integer.parseInt(p[0])==slotNo){
					sb.append(slotNo+";"+p[1]+";"+p[2]+";"+p[3]+";"+newRate+";"+p[5]+";"+p[6]+"\n");
				}
				else{
					sb.append(line+"\n");
				}
			}
			sc.close();
			FileWriter fw = new FileWriter("file/Robots.txt",false);
			fw.write(sb.toString());
			fw.close();
		}catch(Exception e){
			System.out.println("Error updating robot rate.");
		}
	}

	public static void removeRobot(int slotNo){
		try{
			Scanner sc = new Scanner(new File("file/Robots.txt"));
			StringBuilder sb = new StringBuilder();
			while(sc.hasNextLine()){
				String line = sc.nextLine().trim();
				if(line.isEmpty()) continue;
				String[] p = line.split(";");
				if(Integer.parseInt(p[0])==slotNo) continue;
				sb.append(line).append("\n");
			}
			sc.close();
			FileWriter fw = new FileWriter("file/Robots.txt",false);
			fw.write(sb.toString());
			fw.close();
		}catch(Exception e){
			System.out.println("Error removing robot.");
		}
	}

	public static void writeEngineer(int slotNo, int posNo, Engineer eng){
		try{
			FileWriter fw = new FileWriter("file/Engineers.txt",true);
			fw.write(slotNo+";"+posNo+";"+eng.getName()+";"+eng.getDepartment()+";"+eng.getSalary()+"\n");
			fw.close();
		}catch(Exception e){
			System.out.println("Error writing Engineers.txt");
		}
	}

	public static void removeEngineer(int slotNo, int posNo){
		try{
			Scanner sc = new Scanner(new File("file/Engineers.txt"));
			StringBuilder sb = new StringBuilder();
			while(sc.hasNextLine()){
				String line = sc.nextLine().trim();
				if(line.isEmpty()) continue;
				String[] p = line.split(";");
				if(Integer.parseInt(p[0])==slotNo && Integer.parseInt(p[1])==posNo) continue;
				sb.append(line).append("\n");
			}
			sc.close();
			FileWriter fw = new FileWriter("file/Engineers.txt",false);
			fw.write(sb.toString());
			fw.close();
		}catch(Exception e){
			System.out.println("Error removing engineer.");
		}
	}
}
