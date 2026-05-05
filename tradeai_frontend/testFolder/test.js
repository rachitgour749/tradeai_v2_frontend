const xlsx = require("xlsx");
const fs = require("fs");
const os = require("os");
const path = require('path')
function createExcelFile() {
  // Create a worksheet
  const wsData = [['Client ID', 'Broker', 'apiKey', 'secretKey']];
  const ws = xlsx.utils.aoa_to_sheet(wsData);

  // Create a workbook and add the worksheet
  const wb = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wb, ws, 'Sheet1');

  // Specify the output path in the user's downloads folder
  const downloadsPath = path.join(os.homedir(), 'Downloads');
  const outputPath = path.join(downloadsPath, 'clientCredSample.xlsx');

  // Save the workbook to the specified path
  xlsx.writeFile(wb, outputPath);

  
}

createExcelFile();