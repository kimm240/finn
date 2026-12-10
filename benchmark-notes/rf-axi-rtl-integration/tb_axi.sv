`timescale 1ns/1ps
module tb_axi;
 reg clk=0, resetn=0;
 reg [11:0] awaddr=0, araddr=0;
 reg awvalid=0, wvalid=0, bready=0, arvalid=0, rready=0;
 reg [31:0] wdata=0;
 reg [3:0] wstrb=15;
 wire awready, wready, bvalid, arready, rvalid;
 wire [1:0] bresp, rresp;
 wire [31:0] rdata;
 integer fd, rc, v, sample, i, expected[0:10], polls;
 reg [31:0] value;
 rf_axi dut(.s_axi_aclk(clk),.s_axi_aresetn(resetn),
  .s_axi_awaddr(awaddr),.s_axi_awvalid(awvalid),.s_axi_awready(awready),
  .s_axi_wdata(wdata),.s_axi_wstrb(wstrb),.s_axi_wvalid(wvalid),.s_axi_wready(wready),
  .s_axi_bresp(bresp),.s_axi_bvalid(bvalid),.s_axi_bready(bready),
  .s_axi_araddr(araddr),.s_axi_arvalid(arvalid),.s_axi_arready(arready),
  .s_axi_rdata(rdata),.s_axi_rresp(rresp),.s_axi_rvalid(rvalid),.s_axi_rready(rready));
 always #5 clk=~clk;
 initial begin #30000000; $fatal(1,"global watchdog"); end
 task automatic send_aw(input [11:0] a);
 begin @(negedge clk); awaddr=a; awvalid=1; do @(posedge clk); while (!awready); @(negedge clk); awvalid=0; end endtask
 task automatic send_w(input [31:0] d);
 begin @(negedge clk); wdata=d; wvalid=1; do @(posedge clk); while (!wready); @(negedge clk); wvalid=0; end endtask
 task automatic axi_write(input [11:0] a,input [31:0] d,input bit reverse,input [1:0] response);
 begin
  if(reverse) begin send_w(d); send_aw(a); end else begin send_aw(a); send_w(d); end
  while(!bvalid) @(negedge clk);
  if(bresp!==response) $fatal(1,"write response addr=%h got=%d expected=%d",a,bresp,response);
  repeat(2) begin @(negedge clk); if(!bvalid || bresp!==response) $fatal(1,"write backpressure"); end
  bready=1; @(negedge clk); bready=0;
 end endtask
 task automatic axi_read(input [11:0] a,output [31:0] d,input [1:0] response);
 begin
  @(negedge clk); araddr=a; arvalid=1;
  do @(posedge clk); while (!arready);
  @(negedge clk); arvalid=0;
  while(!rvalid) @(negedge clk);
  if(rresp!==response) $fatal(1,"read response addr=%h got=%d expected=%d",a,rresp,response);
  d=rdata;
  repeat(2) begin @(negedge clk); if(!rvalid || rdata!==d || rresp!==response) $fatal(1,"read backpressure"); end
  rready=1; @(negedge clk); rready=0;
 end endtask
 initial begin
  fd=$fopen("fixtures.txt","r"); if(!fd) $fatal(1,"fixture missing");
  repeat(4) @(negedge clk); resetn=1;
  axi_write(12'h100,0,0,2); axi_read(12'h100,value,2);
  for(sample=0;sample<5;sample=sample+1) begin
   for(i=0;i<256;i=i+1) begin
    rc=$fscanf(fd,"%d",v); if(rc!=1) $fatal(1,"input fixture");
    axi_write(12'h400+4*i,v,i%2,0);
   end
   for(i=0;i<11;i=i+1) begin rc=$fscanf(fd,"%d",expected[i]); if(rc!=1) $fatal(1,"output fixture"); end
   axi_write(0,1,0,0);
   axi_write(12'h400,0,1,2);
   polls=0; value=0;
   while(!value[0] && polls<100) begin repeat(4000) @(negedge clk); axi_read(0,value,0); polls=polls+1; end
   if(!value[0] || value[1]) $fatal(1,"compute watchdog status=%h",value);
   axi_read(4,value,0); $display("sample=%0d wrapper_cycles=%0d",sample,value);
   for(i=0;i<11;i=i+1) begin
    axi_read(12'h800+4*i,value,0);
    if($signed(value)!==expected[i]) $fatal(1,"sample=%0d output=%0d got=%0d expected=%0d",sample,i,$signed(value),expected[i]);
   end
  end
  $fclose(fd); $display("TEST_PASS 5 inputs, 55 outputs, split AXI writes, backpressure and errors"); $finish;
 end
endmodule
