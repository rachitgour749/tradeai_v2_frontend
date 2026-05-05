const cron = require('node-cron');
const moment = require('moment-timezone');

//a scheduler to schedule logout every day at 12 am 
const scheduleLogout = (mainWindow) => {    
    // Set the IST timezone
    const IST = 'Asia/Kolkata';
    // Define the cron schedule for 12:00 AM IST
    const schedule = '0 0 * * *';
    // const schedule = '12 18 * * *';
    // Create the cron job
    const task = cron.schedule(schedule, () => {
    const now = moment().tz(IST).format('YYYY-MM-DD HH:mm:ss');
    
    mainWindow.webContents.send("logout.signal", {logout:true});
    
  });
  
    task.start();

}

export{scheduleLogout}
