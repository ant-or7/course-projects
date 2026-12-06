package Entity;
public class Robot{
	
	private String Rname;
	private String Id;
	private int level;
	private double rate;
	private double price;
	private Engineer engineers[];
	
	public Robot(){
		
		engineers=new Engineer[5];
	}
	
	public Robot(String Rname,String Id,int level, double rate,double price,int num){
		
		setRname(Rname);
		setId(Id);
		setLevel(level);
		setRate(rate);
		setPrice(price);
		engineers=new Engineer[num];
	}
    

    public void setRname(String Rname) {
        this.Rname = Rname;
    }
	
	public String getRname() {
        return Rname;
    }

    public void setId(String Id) {
        this.Id = Id;
    }
	
	public String getId() {
        return Id;
    }

    public void setLevel(int level) {
        this.level = level;
    }
	
	public int getLevel() {
        return level;
    }

    public void setRate(double rate) {
        this.rate = rate;
    }
	
	public double getRate() {
        return rate;
    }

    public void setPrice(double price) {
        this.price = price;
    }
	
	public double getPrice() {
        return price;
    }
	
	public void addEngineers(int pos, Engineer e){
		
		if(e==null){
			System.out.println("No Engineer");
			return;
		}
		
		if(pos>=0 && pos<engineers.length){
			if(engineers[pos]==null){
		        engineers[pos]=e;
			}
			else{
				System.out.println("Already Engineer is in that position");
			}
		}
		else{
			System.out.println("Put valid position");
		}
	}
	
	public int getEngineerArraySize() {
    return engineers.length;
}

public Engineer getEngineer(int pos) {
    if (pos >= 0 && pos < engineers.length)
        return engineers[pos];
    return null;
}

public void removeEngineer(int pos) {
    if (pos >= 0 && pos < engineers.length)
        engineers[pos] = null;
}

public String getRobotAsString() {
    StringBuilder sb = new StringBuilder();
    sb.append("Name: ").append(Rname)
      .append(", ID: ").append(Id)
      .append(", Level: ").append(level)
      .append(", Battery: ").append(rate).append("%")
      .append(", Price: $").append(price).append("\n");
    for (int i = 0; i < engineers.length; i++) {
        if (engineers[i] != null) {
            sb.append("  Eng[").append(i).append("]: ")
              .append(engineers[i].getName())
              .append(" | ").append(engineers[i].getDepartment())
              .append(" | $").append(engineers[i].getSalary()).append("\n");
        }
    }
    return sb.toString();
}
	
	public void updateRate(double r){
		rate=r;
	}
	
	public void showDetails(){
		System.out.println("--------"+Rname+"---------");
		System.out.println(" ");
		System.out.println("ID: "+Id);
		System.out.println("AI level: "+level);
		System.out.println("Completion Percentage: "+rate+"%");
		System.out.println("Price: "+price+"$");
		System.out.println(" ");
		System.out.println("----Assigned Engineers----");
		
		for(int i=0; i<engineers.length; i++){
			if(engineers[i]!=null){
				System.out.println(" ");
				System.out.print((i+1)+".");
				engineers[i].showDetails();
			}
		}
	}
	
	public String getshowDetails(){
		String data="";
		data+="--------"+Rname+"---------\n\n";
		data+="ID: "+Id+"\n";
		if(level>=1 && level<=2){
		    data+="AI level: "+level+" (Very basic robot)\n";
		}
		else if(level>=3 && level<=4){
		    data+="AI level: "+level+" (Can follow simple commands)\n";
		}
		else if(level>=5 && level<=6){
		    data+="AI level: "+level+" (Can make small decisions)\n";
		}
		else if(level>=7 && level<=8){
		    data+="AI level: "+level+" (Highly intelligent)\n";
		}
		else if(level>=9 && level<=10){
		    data+="AI level: "+level+" (**Autonomous / Dangerous AI**)\n";
		}
		data+="Completion Percentage: "+rate+"%\n";
		data+="Price: "+price+"$\n\n";
		data+="----Assigned Engineers----\n";
		
		for(int i=0; i<engineers.length; i++){
			if(engineers[i]!=null){
				data+=(i+1)+".";
				data+=engineers[i].getShowDetails();
			}
		}
		data+="\n";
		return data;
	}
	
	public void showAIinfo(){
		System.out.println(" ");
		System.out.print("AI Level	   Meaning\n\n"+
                         "1-2	     Very basic robot\n"+
                         "3-4	     Can follow simple commands\n"+
                         "5-6	     Can make small decisions\n"+
                         "7-8	     Highly intelligent\n"+
                         "9-10	     Autonomous / dangerous AI\n");
		System.out.println(" ");				 
	}
	
	/*public String getShowAIinfo(){
		String data="\n";
		
		         data+="AI Level	   Meaning\n\n"+
                         "1-2	     Very basic robot\n"+
                         "3-4	     Can follow simple commands\n"+
                         "5-6	     Can make small decisions\n"+
                         "7-8	     Highly intelligent\n"+
                         "9-10	     Autonomous / dangerous AI\n";
		data+="\n";
		
		return data;
		
	}*/	
	
	
	
	
}