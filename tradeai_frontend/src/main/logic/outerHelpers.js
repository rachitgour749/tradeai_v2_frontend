//formatting the options date :> trained gpt :))

// Function to get the abbreviated month
function getMonthAbbreviation(month) {
    const months = [
      'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ];
    // Subtract 1 from the month because months are zero-indexed in JavaScript
    return months[parseInt(month, 10) - 1];
  }

const formatOptionDate = (originalDate)=>{  

  try{
      // Extract year, month, and day from the original date string
      const year = originalDate.slice(0, 4);
      const month = originalDate.slice(4, 6);
      const day = originalDate.slice(6, 8);
  
      // Create a new Date object using the extracted values
      const formattedDate = new Date(`${year}-${month}-${day}`);
  
      const formattedString = `${day}-${getMonthAbbreviation(month)}-${year}`;
      // 
      return formattedString
  }catch(e){
    
    
    return 0
  }
}


// formatOptionDate("0")
export{
  formatOptionDate
}
