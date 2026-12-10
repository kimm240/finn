`timescale 1ns/1ps
module tb;
 reg clk=0,rst=1,we=0,run=0,stage=0;
 reg [7:0] addr=0;
 reg signed [7:0] in_data=0,weight=0;
 reg signed [15:0] alt=0;
 wire signed [31:0] result;
 signext_probe dut(.*);
 always #5 clk=~clk;
 initial begin #10000; $fatal(1,"watchdog"); end
 initial begin
  repeat(20) @(negedge clk); rst=0;
  @(negedge clk); we=1; in_data=-15; addr=1;
  @(negedge clk); we=0; run=1; weight=-75;
  @(negedge clk); run=0;
  if(result!==1125) $fatal(1,"negative byte: got=%0d expected=1125",result);
  @(negedge clk); we=1; in_data=51; addr=2;
  @(negedge clk); we=0; run=1; weight=-62;
  @(negedge clk); run=0;
  if(result!==-3162) $fatal(1,"positive byte: got=%0d expected=-3162",result);
  @(negedge clk); stage=1; alt=-200; run=1; weight=7;
  @(negedge clk); run=0;
  if(result!==-1400) $fatal(1,"alternative stage: got=%0d expected=-1400",result);
  $display("TEST_PASS three signed multiplication cases"); $finish;
 end
endmodule
