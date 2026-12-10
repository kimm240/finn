`timescale 1ns/1ps
module tb_bridge;
 reg clk=0, resetn=0;
 reg [11:0] awaddr=0, araddr=0;
 reg awvalid=0,wvalid=0,bready=0,arvalid=0,rready=0;
 reg [31:0] wdata=0; reg [3:0] wstrb=15;
 wire awready,wready,bvalid,arready,rvalid;
 wire [1:0] bresp,rresp; wire [31:0] rdata;
 wire [7:0] tx_data; wire tx_valid; reg tx_ready=0;
 reg [31:0] rx_data=0; reg rx_valid=0; wire rx_ready;
 integer count=0,rx_index=0,tick=0,sample,i; reg emitting=0; reg [31:0] value;
 finn_axi_bridge dut(.s_axi_aclk(clk),.s_axi_aresetn(resetn),
 .s_axi_awaddr(awaddr),.s_axi_awvalid(awvalid),.s_axi_awready(awready),
 .s_axi_wdata(wdata),.s_axi_wstrb(wstrb),.s_axi_wvalid(wvalid),.s_axi_wready(wready),
 .s_axi_bresp(bresp),.s_axi_bvalid(bvalid),.s_axi_bready(bready),
 .s_axi_araddr(araddr),.s_axi_arvalid(arvalid),.s_axi_arready(arready),
 .s_axi_rdata(rdata),.s_axi_rresp(rresp),.s_axi_rvalid(rvalid),.s_axi_rready(rready),
 .to_finn_tdata(tx_data),.to_finn_tvalid(tx_valid),.to_finn_tready(tx_ready),
 .from_finn_tdata(rx_data),.from_finn_tvalid(rx_valid),.from_finn_tready(rx_ready));
 always #5 clk=~clk;
 initial begin #2000000; $fatal(1,"global watchdog"); end
 /* Mock FINN verifies input order and applies deterministic backpressure. */
 always @(negedge clk) begin
  tick=tick+1; tx_ready=resetn && !emitting && (tick%4!=0);
  rx_valid=emitting && (tick%3!=0);
  rx_data=(rx_index%2) ? ((32'h04000000-1000-rx_index)&32'h03ffffff) : (32'h00001234+rx_index);
 end
 always @(posedge clk) begin
  if(resetn && tx_valid && tx_ready) begin
   if(tx_data !== ((count/2)+(count%2)*128)) $fatal(1,"stream order at %0d got=%d",count,tx_data);
   count=count+1;
   if(count==256) begin count=0; emitting=1; rx_index=0; end
  end
  if(resetn && rx_valid && rx_ready) begin
   rx_index=rx_index+1;
   if(rx_index==11) begin emitting=0; rx_index=0; end
  end
 end
 task automatic send_aw(input [11:0] a); begin @(negedge clk); awaddr=a; awvalid=1; do @(posedge clk); while(!awready); @(negedge clk); awvalid=0; end endtask
 task automatic send_w(input [31:0] d); begin @(negedge clk); wdata=d; wvalid=1; do @(posedge clk); while(!wready); @(negedge clk); wvalid=0; end endtask
 task automatic wr(input [11:0] a,input [31:0] d,input bit rev,input [1:0] expect_resp);
 begin
  if(rev) begin send_w(d); send_aw(a); end else begin send_aw(a); send_w(d); end
  while(!bvalid) @(negedge clk);
  if(bresp!==expect_resp) $fatal(1,"write response %h %d",a,bresp);
  repeat(2) begin @(negedge clk); if(!bvalid || bresp!==expect_resp) $fatal(1,"write backpressure"); end
  bready=1; @(negedge clk); bready=0;
 end endtask
 task automatic rd(input [11:0] a,output [31:0] d,input [1:0] expect_resp);
 begin
  @(negedge clk); araddr=a; arvalid=1; do @(posedge clk); while(!arready);
  @(negedge clk); arvalid=0; while(!rvalid) @(negedge clk);
  if(rresp!==expect_resp) $fatal(1,"read response %h",a);
  d=rdata; repeat(2) begin @(negedge clk); if(!rvalid || rdata!==d) $fatal(1,"read backpressure"); end
  rready=1; @(negedge clk); rready=0;
 end endtask
 initial begin
  repeat(4) @(negedge clk); resetn=1;
  wr(12'h100,0,0,2); rd(12'h100,value,2);
  for(sample=0;sample<2;sample=sample+1) begin
   for(i=0;i<256;i=i+1) wr(12'h400+4*i,i,i%2,0);
   wr(0,1,0,0); wr(12'h400,0,1,2);
   value=0;
   while(!value[0]) begin repeat(50) @(negedge clk); rd(0,value,0); end
   for(i=0;i<11;i=i+1) begin
    rd(12'h800+4*i,value,0);
    if(i%2) begin if($signed(value)!==(-1000-i)) $fatal(1,"negative output %d got %d",i,$signed(value)); end
    else if(value!==(32'h00001234+i)) $fatal(1,"positive output %d got %h",i,value);
   end
   rd(4,value,0); if(value==0) $fatal(1,"zero cycle count");
  end
  $display("TEST_PASS 2 mocked streams, 512 reordered bytes, 22 outputs, backpressure and invalid accesses"); $finish;
 end
endmodule
