`timescale 1ns/1ps
module finn_axi_bridge(
 (* X_INTERFACE_INFO = "xilinx.com:signal:clock:1.0 s_axi_aclk CLK", X_INTERFACE_PARAMETER = "XIL_INTERFACENAME s_axi_aclk, ASSOCIATED_BUSIF s_axi:to_finn:from_finn, ASSOCIATED_RESET s_axi_aresetn, FREQ_HZ 25000000" *) input wire s_axi_aclk,
 (* X_INTERFACE_INFO = "xilinx.com:signal:reset:1.0 s_axi_aresetn RST", X_INTERFACE_PARAMETER = "XIL_INTERFACENAME s_axi_aresetn, POLARITY ACTIVE_LOW" *) input wire s_axi_aresetn,
 input wire [11:0] s_axi_awaddr, input wire s_axi_awvalid, output wire s_axi_awready,
 input wire [31:0] s_axi_wdata, input wire [3:0] s_axi_wstrb, input wire s_axi_wvalid, output wire s_axi_wready,
 output reg [1:0] s_axi_bresp, output reg s_axi_bvalid, input wire s_axi_bready,
 input wire [11:0] s_axi_araddr, input wire s_axi_arvalid, output wire s_axi_arready,
 output reg [31:0] s_axi_rdata, output reg [1:0] s_axi_rresp, output reg s_axi_rvalid, input wire s_axi_rready,
 output wire [7:0] to_finn_tdata, output wire to_finn_tvalid, input wire to_finn_tready,
 input wire [31:0] from_finn_tdata, input wire from_finn_tvalid, output wire from_finn_tready
);
 reg aw_pending,w_pending,running,completed;
 reg [11:0] aw_addr; reg [31:0] w_data; reg [3:0] w_strb;
 reg [7:0] inputs [0:255]; reg [31:0] outputs [0:10];
 reg [8:0] sent; reg [3:0] received; reg [31:0] cycles;
 assign s_axi_awready=!aw_pending && !s_axi_bvalid;
 assign s_axi_wready=!w_pending && !s_axi_bvalid;
 assign s_axi_arready=!s_axi_rvalid;
 /* The QONNX input is [2,128]; FINN's stream is [128,2]. */
 assign to_finn_tdata=inputs[{sent[0],sent[7:1]}];
 assign to_finn_tvalid=running && sent<256;
 assign from_finn_tready=running && received<11;
 always @(posedge s_axi_aclk) begin
  if (!s_axi_aresetn) begin
   aw_pending<=0; w_pending<=0; s_axi_bvalid<=0; s_axi_bresp<=0;
   s_axi_rvalid<=0; s_axi_rresp<=0; s_axi_rdata<=0;
   aw_addr<=0; w_data<=0; w_strb<=0; running<=0; completed<=0;
   sent<=0; received<=0; cycles<=0;
  end else begin
   if (s_axi_awready && s_axi_awvalid) begin aw_pending<=1; aw_addr<=s_axi_awaddr; end
   if (s_axi_wready && s_axi_wvalid) begin w_pending<=1; w_data<=s_axi_wdata; w_strb<=s_axi_wstrb; end
   if (s_axi_bvalid && s_axi_bready) s_axi_bvalid<=0;
   if (aw_pending && w_pending && !s_axi_bvalid) begin
    aw_pending<=0; w_pending<=0; s_axi_bvalid<=1; s_axi_bresp<=0;
    if (aw_addr==12'h000) begin
     if (w_strb[0] && w_data[0]) begin
      if (running) s_axi_bresp<=2'b10;
      else begin running<=1; completed<=0; sent<=0; received<=0; cycles<=0; end
     end
    end else if (aw_addr>=12'h400 && aw_addr<12'h800 && aw_addr[1:0]==0) begin
     if (running) s_axi_bresp<=2'b10;
     else if (w_strb[0]) inputs[(aw_addr-12'h400)>>2]<=w_data[7:0];
    end else s_axi_bresp<=2'b10;
   end
   if (running) begin
    cycles<=cycles+1;
    if (to_finn_tvalid && to_finn_tready) sent<=sent+1;
    if (from_finn_tvalid && from_finn_tready) begin
     /* FINN current folded model emits INT26, padded to a 32-bit AXI beat. */
     outputs[received]<={{6{from_finn_tdata[25]}},from_finn_tdata[25:0]};
     if (received==10) begin running<=0; completed<=1; end
     else received<=received+1;
    end
   end
   if (s_axi_rvalid && s_axi_rready) s_axi_rvalid<=0;
   if (s_axi_arready && s_axi_arvalid) begin
    s_axi_rvalid<=1; s_axi_rresp<=0; s_axi_rdata<=0;
    if (s_axi_araddr==12'h000) s_axi_rdata<={30'b0,running,completed};
    else if (s_axi_araddr==12'h004) s_axi_rdata<=cycles;
    else if (s_axi_araddr>=12'h800 && s_axi_araddr<12'h82c && s_axi_araddr[1:0]==0)
     s_axi_rdata<=outputs[(s_axi_araddr-12'h800)>>2];
    else s_axi_rresp<=2'b10;
   end
  end
 end
endmodule

module finn_tie_low(output wire zero);
assign zero = 1'b0;
endmodule
