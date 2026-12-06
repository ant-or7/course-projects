package Entity;
public class Engineer{
	
	private String name;
	private String department;
	private double salary;
	
	public Engineer(String n, String d, double s){
		setName(n);
		setDepartment(d);
		setSalary(s);
	}
	
	public void setName(String n){
		name=n;
	}
	
	public void setDepartment(String d){
		department=d;
	}
	
	public void setSalary(double salary){
		this.salary=salary;
	}
	
	public String getName(){
		return name;
	}
	
	public String getDepartment(){
		return department;
	}
	
	public double getSalary(){
		return salary;
	}
	
	public void showDetails(){
		System.out.println("Name: "+name);
		System.out.println("Department: "+department);
		System.out.println("Salary: "+salary+"$");
	}
	
	public String getShowDetails(){
		String data=" ";
		data+="Name: "+name+"\n";
		data+="Department: "+department+"\n";
		data+="Salary: "+salary+"$\n";
		return data;
	}
	
}